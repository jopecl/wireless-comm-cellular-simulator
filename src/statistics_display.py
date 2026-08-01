"""Collect simulation results across Monte Carlo snapshots and report/plot statistics."""

import numpy as np
import matplotlib.pyplot as plt


class StatisticsDisplay:
    """
    Collects simulation results (e.g. SIR) across all snapshots,
    provides basic statistics and CDF plotting.
    """

    def __init__(self):
        self.values = []

    def add(self, vals):
        """Add a list or array of simulation results (for one snapshot)."""
        self.values.extend(np.asarray(vals).flatten())

    def get_statistics(self):
        """Returns a dictionary of basic statistics."""
        arr = np.array(self.values)
        return {
            'mean': np.mean(arr),
            'median': np.median(arr),
            'std': np.std(arr),
            'p10': np.percentile(arr, 10),
            'p90': np.percentile(arr, 90),
            'min': np.min(arr),
            'max': np.max(arr),
            'count': arr.size,
        }

    def print_report(self, as_db=False, label='SIR'):
        arr = np.array(self.values)
        if as_db:
            arr = 10 * np.log10(arr[arr > 0])  # Avoid -inf for nonpositive SIRs
            label = label + " (dB)"
        stats = self.get_statistics()
        print(f"\n--- {label} Statistics ---")
        print(f"Count: {stats['count']}")
        print(f"Mean: {np.mean(arr):.2f}")
        print(f"Median:{np.median(arr):.2f}")
        print(f"Std: {np.std(arr):.2f}")
        print(f"10th %ile: {np.percentile(arr,10):.2f}")
        print(f"90th %ile: {np.percentile(arr,90):.2f}")
        print(f"Min: {np.min(arr):.2f}")
        print(f"Max: {np.max(arr):.2f}")

    def plot_cdf(self, as_db=False, label='SIR'):
        arr = np.array(self.values)
        if as_db:
            arr = 10 * np.log10(arr[arr > 0])
            label = label + " (dB)"
        arr = np.sort(arr)
        y = np.linspace(0, 1, len(arr))
        plt.figure(figsize=(8, 5))
        plt.plot(arr, y, label=label)
        plt.xlabel(label)
        plt.ylabel('CDF')
        plt.grid()
        plt.legend()
        plt.title(f"CDF of {label}")
        plt.show()
