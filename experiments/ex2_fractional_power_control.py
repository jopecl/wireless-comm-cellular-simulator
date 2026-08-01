"""
Exercise 2 — Optimizing the fractional power control (FPC) exponent.

With reuse factor K=3 fixed, sweeps the FPC exponent beta and selects the value
that maximizes the fraction of users achieving SIR >= -5 dB, then plots the CDF
of SIR under that optimal beta.

Fractional power control scales transmit power as d^(beta * v), partially
compensating for path loss: beta=0 is no compensation, beta=1 is full
compensation. The optimum trades a user's own signal strength against the
interference they generate for neighbouring cells.
"""

import matplotlib.pyplot as plt
import numpy as np

import _bootstrap  # noqa: F401  (puts src/ on sys.path)
from cellular_layout import CellularLayout
from channel_model import ChannelModel
from sir_calculator import SIRCalculator

NUM_SNAPSHOTS = 50000
REUSE_FACTOR = 3
BETA_GRID = [0.4, 0.45, 0.4750, 0.50, 0.525, 0.55]
SIR_TARGET_DB = -5


def main():
    # --- 1. Static setup ---
    layout = CellularLayout()
    bs_map = layout.bs_map
    num_cells = len(bs_map)
    sectors_per_cell = layout.NUM_SECTORS_PER_CELL
    channel = ChannelModel(v=3.8, sigma_sf=8.0)

    best_beta = None
    best_sir_db = None
    best_prob = -1

    # --- 2. Sweep over beta ---
    for beta in BETA_GRID:
        sir_calc = SIRCalculator(
            channel_model=channel,
            reuse_factor=REUSE_FACTOR,
            bs_map=bs_map,
            num_cells=num_cells,
            sectors_per_cell=sectors_per_cell,
            fpc_exponent=beta,
        )

        current_sirs = []
        for snapshot in range(NUM_SNAPSHOTS):
            all_users = layout.place_all_users()
            sir, desired, interf = sir_calc.compute_sir_for_user(0, all_users)
            current_sirs.append(sir)

            if snapshot % 5000 == 0:
                print(f"  Snapshot {snapshot}/{NUM_SNAPSHOTS} completed for beta={beta}")

        data_linear = np.array(current_sirs)
        data_linear = data_linear[data_linear > 0]
        data_db = 10 * np.log10(data_linear)
        prob = np.mean(data_db >= SIR_TARGET_DB)

        if prob > best_prob:
            best_prob = prob
            best_beta = beta
            best_sir_db = data_db.copy()

    print(
        f"The optimal FPC exponent is {best_beta} with "
        f"{100 * best_prob:.2f}% of users having SIR >= {SIR_TARGET_DB} dB"
    )

    # --- 3. Final CDF with the optimal beta ---
    sorted_data = np.sort(best_sir_db)
    yvals = np.arange(len(sorted_data)) / float(len(sorted_data))

    plt.figure(figsize=(8, 5))
    plt.plot(sorted_data, yvals, label=f"K=3, FPC (beta={best_beta:.2f})", linewidth=2)
    plt.axvline(x=SIR_TARGET_DB, color="gray", linestyle=":", label=f"SIR = {SIR_TARGET_DB} dB")
    plt.title("CDF of SIR with Optimal Fractional Power Control (K=3)")
    plt.xlabel("SIR (dB)")
    plt.ylabel("Probability (CDF)")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.show()


if __name__ == "__main__":
    main()
