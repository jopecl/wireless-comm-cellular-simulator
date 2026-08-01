"""Uplink Signal-to-Interference Ratio (SIR) computation with sector directionality."""

import numpy as np

from frequency_reuse import build_cochannel_table


class SIRCalculator:
    """
    Computes uplink SIR for a given user and snapshot, including sector
    directionality (120-degree beams) and table-based co-channel interference lookup.
    """

    def __init__(self, channel_model, reuse_factor, bs_map,
                 num_cells=19, sectors_per_cell=3, fpc_exponent=None):
        self.channel = channel_model
        self.bs_map = bs_map
        self.num_cells = num_cells
        self.sectors_per_cell = sectors_per_cell
        self.num_sectors = num_cells * sectors_per_cell
        self.fpc_exponent = fpc_exponent
        self.cochannel_table = build_cochannel_table(reuse_factor, self.num_sectors)

    def get_sector_angle(self, sector_idx):
        """Boresight is fixed at 330 degrees, so the beam spans 270 deg to 30 deg."""
        return 330 * np.pi / 180.0

    def get_antenna_gain(self, user_pos, bs_center, sector_angle, beam_width_deg=120):
        """Returns 1.0 if the user is inside the sector's beam, else 0 (ideal pattern)."""
        dx = user_pos[0] - bs_center[0]
        dy = user_pos[1] - bs_center[1]
        user_angle = np.arctan2(dy, dx) % (2 * np.pi)
        sector_angle = sector_angle % (2 * np.pi)
        angle_diff = (user_angle - sector_angle + np.pi) % (2 * np.pi) - np.pi  # [-pi, pi]
        half_beam = beam_width_deg * np.pi / 360
        return 1.0 if abs(angle_diff) <= half_beam else 0.0

    def get_power_control_factor(self, user_pos, bs_center):
        """
        Fractional power control factor based on distance.
        Returns 1 (no power control) if fpc_exponent is None.
        """
        if self.fpc_exponent is None:
            return 1.0
        dx = user_pos[0] - bs_center[0]
        dy = user_pos[1] - bs_center[1]
        distance = np.hypot(dx, dy)
        if distance <= 0:
            return 1.0

        u = getattr(self.channel, 'v', 3.8)  # path loss exponent
        beta = self.fpc_exponent
        return distance ** (beta * u)

    def compute_sir_for_user(self, user_idx, all_users):
        """Computes SIR for a single user (with directionality and table-based interference)."""
        user_pos, bs_idx, sector_idx = all_users[user_idx]
        bs_center = self.bs_map[bs_idx]
        sector_global_idx = bs_idx * self.sectors_per_cell + sector_idx
        sector_angle = self.get_sector_angle(sector_global_idx)

        # Desired signal
        link_gain, _, _, _ = self.channel.get_total_channel_gain(user_pos, bs_center)
        ant_gain_des = self.get_antenna_gain(user_pos, bs_center, sector_angle)
        pc_factor_des = self.get_power_control_factor(user_pos, bs_center)
        desired_power = link_gain * ant_gain_des * pc_factor_des

        # Interference from co-channel sectors
        interference_power = 0.0
        for interferer_idx in self.cochannel_table[sector_global_idx]:
            interfere_user_pos, interfere_bs_idx, _ = all_users[interferer_idx]
            interfere_bs_center = self.bs_map[interfere_bs_idx]
            gain_interf = self.channel.get_total_channel_gain(interfere_user_pos, bs_center)[0]
            ant_gain_interf = self.get_antenna_gain(interfere_user_pos, bs_center, sector_angle)
            pc_factor_int = self.get_power_control_factor(interfere_user_pos, interfere_bs_center)
            interference_power += gain_interf * ant_gain_interf * pc_factor_int

        sir = desired_power / interference_power if interference_power > 0 else np.inf
        return sir, desired_power, interference_power
