"""
Exercise 3 — Sensitivity of optimal power control to the propagation environment.

Repeats the Exercise 2 beta sweep for three path loss exponents
(v = 3.8, 3.0, 4.5), re-optimizing the FPC exponent independently for each, and
overlays the resulting SIR CDFs.

The question this answers: does the optimal power control setting depend on the
propagation environment, or does one beta work across environments?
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
V_VALUES = [3.8, 3.0, 4.5]
SIR_TARGET_DB = -5


def main():
    # --- 1. Static setup ---
    layout = CellularLayout()
    bs_map = layout.bs_map
    num_cells = len(bs_map)
    sectors_per_cell = layout.NUM_SECTORS_PER_CELL

    simulation_results = {}

    # --- 2. Outer sweep over path loss exponent ---
    for v in V_VALUES:
        best_beta = None
        best_prob = -1
        best_sir_db = None
        channel = ChannelModel(v=v, sigma_sf=8.0)

        # --- Inner sweep over beta ---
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
                    print(
                        f"  Snapshot {snapshot}/{NUM_SNAPSHOTS} completed "
                        f"for beta={beta} and v={v}"
                    )

            data_linear = np.array(current_sirs)
            data_linear = data_linear[data_linear > 0]
            data_db = 10 * np.log10(data_linear)
            prob = np.mean(data_db >= SIR_TARGET_DB)

            if prob > best_prob:
                best_prob = prob
                best_beta = beta
                best_sir_db = data_db.copy()

        simulation_results[v] = {
            "best_beta": best_beta,
            "best_prob": best_prob,
            "best_sir_db": best_sir_db,
        }
        print(
            f"v={v}: optimal beta = {best_beta} "
            f"({100 * best_prob:.2f}% of users at SIR >= {SIR_TARGET_DB} dB)"
        )

    # --- 3. Overlay all CDFs ---
    plt.figure(figsize=(8, 5))
    for v in V_VALUES:
        sorted_data = np.sort(simulation_results[v]["best_sir_db"])
        yvals = np.arange(len(sorted_data)) / float(len(sorted_data))
        plt.plot(
            sorted_data, yvals,
            label=f"v={v}, FPC (beta={simulation_results[v]['best_beta']:.2f})",
            linewidth=2,
        )

    plt.axvline(x=SIR_TARGET_DB, color="gray", linestyle=":", label=f"SIR = {SIR_TARGET_DB} dB")
    plt.title("CDF of SIR for Different Channel Model v-values")
    plt.xlabel("SIR (dB)")
    plt.ylabel("Probability (CDF)")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.show()


if __name__ == "__main__":
    main()
