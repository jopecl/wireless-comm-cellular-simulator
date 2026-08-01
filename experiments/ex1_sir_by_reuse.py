"""
Exercise 1 — Uplink SIR versus frequency reuse factor.

Runs Monte Carlo snapshots over the 19-cell grid for reuse factors K = 1, 3, 9
and plots the CDF of uplink SIR for each, with no power control applied.
"""

import matplotlib.pyplot as plt
import numpy as np

import _bootstrap  # noqa: F401  (puts src/ on sys.path)
from cellular_layout import CellularLayout
from channel_model import ChannelModel
from sir_calculator import SIRCalculator

NUM_SNAPSHOTS = 10000
REUSE_FACTORS = [1, 3, 9]


def main():
    # --- 1. Static setup ---
    # Layout and channel are built once so the physical world is identical
    # across reuse factors, isolating the effect of the reuse pattern itself.
    layout = CellularLayout()
    bs_map = layout.bs_map
    num_cells = len(bs_map)
    sectors_per_cell = layout.NUM_SECTORS_PER_CELL
    channel = ChannelModel(v=3.8, sigma_sf=8.0)

    simulation_results = {}

    # --- 2. Simulation loop ---
    for reuse_factor in REUSE_FACTORS:
        print("\n" + "=" * 50)
        print(f" SIMULATING REUSE FACTOR K = {reuse_factor}")
        print("=" * 50)

        sir_calc = SIRCalculator(
            channel_model=channel,
            reuse_factor=reuse_factor,
            bs_map=bs_map,
            num_cells=num_cells,
            sectors_per_cell=sectors_per_cell,
        )

        current_k_sirs = []
        for snapshot in range(NUM_SNAPSHOTS):
            all_users = layout.place_all_users()
            sir, desired, interf = sir_calc.compute_sir_for_user(0, all_users)
            current_k_sirs.append(sir)

            if snapshot % 1000 == 0:
                print(f"  Snapshot {snapshot}/{NUM_SNAPSHOTS} completed.")

        simulation_results[reuse_factor] = np.array(current_k_sirs)

    # --- 3. Unified plotting & analysis ---
    print("\n" + "=" * 50)
    print(" FINAL ANALYSIS")
    print("=" * 50)

    plt.figure(figsize=(10, 6))
    colors = ["r", "b", "g"]

    for idx, K in enumerate(REUSE_FACTORS):
        data_linear = simulation_results[K]
        data_linear = data_linear[data_linear > 0]  # drop zeros to avoid -inf
        data_db = 10 * np.log10(data_linear)

        median_val = np.percentile(data_db, 50)
        p03_val = np.percentile(data_db, 3)
        p20_val = np.percentile(data_db, 20)
        p80_val = np.percentile(data_db, 80)

        print(
            f"Reuse Factor {K}: "
            f"3rd % = {p03_val:6.2f} dB, "
            f"20th % = {p20_val:6.2f} dB, "
            f"Median = {median_val:6.2f} dB, "
            f"80th % = {p80_val:6.2f} dB"
        )

        sorted_data = np.sort(data_db)
        yvals = np.arange(len(sorted_data)) / float(len(sorted_data))

        plt.plot(
            sorted_data, yvals,
            label=f"K={K} (Median: {median_val:.1f} dB, 3%: {p03_val:.1f} dB)",
            color=colors[idx], linewidth=2,
        )
        plt.plot(median_val, 0.5, "o", color=colors[idx], markersize=8, markeredgecolor="k")
        plt.plot(p03_val, 0.03, "s", color=colors[idx], markersize=8, markeredgecolor="k")

    plt.title("CDF of Uplink SIR for Different Reuse Factors")
    plt.xlabel("SIR (dB)")
    plt.ylabel("Probability (CDF)")
    plt.axhline(0.5, color="gray", linestyle=":", linewidth=1)
    plt.text(-9, 0.52, "50% Threshold", color="gray", fontsize=8, va="bottom")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.xlim(-30, 70)
    plt.ylim(0, 1)
    plt.show()


if __name__ == "__main__":
    main()
