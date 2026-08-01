"""Cellular network geometry: base station placement and user distribution."""

import numpy as np
import matplotlib.pyplot as plt


class CellularLayout:
    """
    Encapsulates the geometry of the cellular network: BS coordinates, sector geometry,
    and user placement for Monte Carlo snapshots.
    """

    def __init__(self, R=1.0):
        self.R = R
        self.D = np.sqrt(3) * R
        self.NUM_CELLS = 19
        self.NUM_SECTORS_PER_CELL = 3
        self.sector_vectors = self.get_sector_vectors()
        self.bs_map = self.create_bs_map()

    def get_sector_vectors(self):
        """
        Returns the three pairs of vectors that define the 3
        diamond-shaped sectors of a hexagonal cell (flat-top orientation).
        """
        R = self.R
        v_30 = np.array([R * np.cos(np.pi / 6), R * np.sin(np.pi / 6)])  # 30 deg
        v_150 = np.array([R * np.cos(5 * np.pi / 6), R * np.sin(5 * np.pi / 6)])  # 150 deg
        v_270 = np.array([R * np.cos(3 * np.pi / 2), R * np.sin(3 * np.pi / 2)])  # 270 deg
        sector_vectors = [
            (v_270, v_30),   # Sector 1 (Right, 270 to 30 deg)
            (v_30, v_150),   # Sector 2 (Top-Left, 30 to 150 deg)
            (v_150, v_270),  # Sector 3 (Bottom-Left, 150 to 270 deg)
        ]
        return sector_vectors

    def create_bs_map(self):
        """Creates the (x, y) coordinates for all 19 Base Stations."""
        D = self.D
        bs_coords = [np.array([0, 0])]
        inner_ring_vectors = []
        # Inner ring (6 BS)
        for i in range(6):
            angle = i * np.pi / 3
            v = np.array([D * np.cos(angle), D * np.sin(angle)])
            inner_ring_vectors.append(v)
            bs_coords.append(v)
        # Outer ring (12 BS)
        for i in range(6):
            v_double = 2 * inner_ring_vectors[i]
            bs_coords.append(v_double)
            v_sum = inner_ring_vectors[i] + inner_ring_vectors[(i + 1) % 6]
            bs_coords.append(v_sum)
        return bs_coords

    def place_all_users(self):
        """
        Places one user randomly and uniformly within each sector of each cell.
        Returns a list: (user_pos, bs_index, sector_index)
        """
        all_users = []
        for bs_index, bs_center in enumerate(self.bs_map):
            for sector_index, (v_a, v_b) in enumerate(self.sector_vectors):
                a = np.random.rand()
                b = np.random.rand()
                user_local_pos = a * v_a + b * v_b
                user_global_pos = bs_center + user_local_pos
                all_users.append((user_global_pos, bs_index, sector_index))
        return all_users

    def plot_simulation_map(self, all_users):
        """Visualizes the map and user placement (hex boundary and sector diamonds)."""
        R = self.R
        fig, ax = plt.subplots(figsize=(12, 12))

        bs_xy = np.array(self.bs_map)
        ax.scatter(bs_xy[:, 0], bs_xy[:, 1], c='red', marker='s', s=100,
                   label='Base Stations (BS)', zorder=5)

        user_xy = np.array([pos for (pos, _, _) in all_users])
        ax.scatter(user_xy[:, 0], user_xy[:, 1], c='blue', marker='.', s=10,
                   label='Users (1 per sector)', zorder=4)

        sector_vectors = self.sector_vectors
        for bs_center in self.bs_map:
            # Draw the 3 rhombus sectors
            for (v_a, v_b) in sector_vectors:
                p1 = bs_center
                p2 = bs_center + v_a
                p3 = bs_center + v_b
                p4 = bs_center + v_a + v_b
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], 'k--', lw=0.5, zorder=3)
                ax.plot([p1[0], p3[0]], [p1[1], p3[1]], 'k--', lw=0.5, zorder=3)
                ax.plot([p2[0], p4[0]], [p2[1], p4[1]], 'k--', lw=0.5, zorder=3)
                ax.plot([p3[0], p4[0]], [p3[1], p4[1]], 'k--', lw=0.5, zorder=3)
            # Draw the hex boundary for this cell
            for i in range(6):
                angle_1 = (i * 60 + 30) * np.pi / 180
                angle_2 = ((i + 1) * 60 + 30) * np.pi / 180
                x1 = bs_center[0] + R * np.cos(angle_1)
                y1 = bs_center[1] + R * np.sin(angle_1)
                x2 = bs_center[0] + R * np.cos(angle_2)
                y2 = bs_center[1] + R * np.sin(angle_2)
                ax.plot([x1, x2], [y1, y2], 'k-', lw=1.5, zorder=3)

        ax.set_title('Simulation Map (1 Snapshot)')
        ax.set_xlabel('X Coordinate')
        ax.set_ylabel('Y Coordinate')
        ax.legend()
        ax.grid(True)
        ax.set_aspect('equal')
        plt.show()
