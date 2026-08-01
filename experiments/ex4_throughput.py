"""
Exercise 4 — From SIR to user throughput.

Converts the SIR distributions of Exercise 1 into achievable throughput by
applying a 4 dB implementation gap to get an effective SNR, computing spectral
efficiency via Shannon, and scaling by the bandwidth each reuse factor actually
gets per sector.

This is where the reuse trade-off becomes concrete: K=9 gives every user a much
better SIR, but each sector only gets 1/9 of the spectrum, so mean throughput
drops. K=1 gives the highest mean throughput but leaves cell-edge users starved.
"""

import matplotlib.pyplot as plt
import numpy as np

import _bootstrap  # noqa: F401  (puts src/ on sys.path)
from cellular_layout import CellularLayout
from channel_model import ChannelModel
from sir_calculator import SIRCalculator

NUM_SNAPSHOTS = 10000
REUSE_FACTORS = [1, 3, 9]
TOTAL_BANDWIDTH = 100e6  # 100 MHz system bandwidth
SNR_GAP_DB = 4.0         # implementation gap from Shannon capacity


def main():
    # --- 1. Static setup ---
    layout = CellularLayout()
    bs_map = layout.bs_map
    num_cells = len(bs_map)
    sectors_per_cell = layout.NUM_SECTORS_PER_CELL
    channel = ChannelModel(v=3.8, sigma_sf=8.0)

    simulation_results = {}

    # --- 2. Simulation loop (SIR collection) ---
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

    # --- 3. Throughput analysis & CDF ---
    print("\n" + "=" * 50)
    print(" FINAL ANALYSIS (THROUGHPUT)")
    print("=" * 50)

    plt.figure(figsize=(10, 6))
    colors = ["r", "b", "g"]

    for idx, K in enumerate(REUSE_FACTORS):
        # 3.1 Take SIR samples (linear) and remove non-positive
        sir_linear = simulation_results[K]
        sir_linear = sir_linear[sir_linear > 0]

        # 3.2 Convert SIR -> effective SNR with a 4 dB gap
        sir_db = 10 * np.log10(sir_linear)
        snr_eff_db = sir_db - SNR_GAP_DB
        snr_eff_lin = 10 ** (snr_eff_db / 10.0)

        # 3.3 Spectral efficiency (bits/s/Hz)
        eta = np.log2(1.0 + snr_eff_lin)

        # 3.4 Bandwidth per sector for this reuse factor
        B = TOTAL_BANDWIDTH / K

        # 3.5 Throughput per user (bits/s)
        R = B * eta

        # 3.6 Statistics: mean and 97%-likely
        avg_R = np.mean(R)
        R_97 = np.percentile(R, 3)  # 3rd percentile => 97% of users above it

        print(
            f"Reuse Factor {K}: "
            f"Mean throughput = {avg_R / 1e6:8.2f} Mbit/s, "
            f"97%-likely throughput = {R_97 / 1e6:8.2f} Mbit/s"
        )

        # 3.7 CDF of throughput
        sorted_R = np.sort(R)
        yvals = np.arange(len(sorted_R)) / float(len(sorted_R))
        plt.plot(sorted_R / 1e6, yvals, label=f"K={K}", color=colors[idx], linewidth=2)

    # --- 4. Graph formatting ---
    plt.title("CDF of Uplink Throughput for Different Reuse Factors")
    plt.xlabel("Throughput (Mbit/s)")
    plt.ylabel("Probability (CDF)")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.ylim(0, 1)
    plt.xlim(0, 1000)
    plt.show()


if __name__ == "__main__":
    main()
