"""Path loss and log-normal shadow fading channel model."""

import numpy as np


class ChannelModel:
    """
    Channel and Link Model:
      - Path loss: gain = alpha / d^v
      - Shadow fading: log-normal (sigma_sf dB)
    Usage: for each user-to-BS link, call get_total_channel_gain(user_pos, bs_pos)
    """

    def __init__(self, v=3.8, alpha=1.0, sigma_sf=8.0, min_distance=1e-3):
        self.v = v                    # Path loss exponent
        self.alpha = alpha            # Path loss scaling (typically 1)
        self.sigma_sf = sigma_sf      # Log-normal shadow fading std dev (dB)
        self.min_distance = min_distance  # Avoid division by zero

    def get_path_loss(self, d):
        """Returns channel gain due to path loss ONLY (linear scale): gain = alpha / d^v."""
        d_eff = np.maximum(d, self.min_distance)
        return self.alpha / (d_eff ** self.v)

    def get_shadow_fading(self):
        """
        Returns a random shadow fading gain (linear scale).
        Log-normal: 10^(X/10), X ~ N(0, sigma_sf^2)
        """
        fading_db = np.random.normal(0, self.sigma_sf)
        return 10 ** (fading_db / 10)

    def get_total_channel_gain(self, user_pos, bs_pos):
        """
        Computes the total channel gain (path loss * shadow fading)
        between a user and its base station.
        """
        distance = np.linalg.norm(np.array(user_pos) - np.array(bs_pos))
        pl_gain = self.get_path_loss(distance)
        sf_gain = self.get_shadow_fading()
        total_gain = pl_gain * sf_gain
        return total_gain, distance, pl_gain, sf_gain
