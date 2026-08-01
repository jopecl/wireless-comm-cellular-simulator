"""Frequency reuse pattern assignment for reuse factors 1, 3, and 9."""


class FrequencyReuse:
    """
    Assigns a frequency/channel per sector based on the reuse factor (1, 3, or 9).
    For K=3 and K=9 on a fixed 19-cell grid, uses hard-coded patterns designed to
    maximize the distance between co-channel cells.
    """

    # Hard-coded channel assignment for K=3 on 19-cell hexagonal grid (57 sectors total)
    REUSE_3_PATTERN = [0, 1, 2] * 19

    # Hard-coded channel assignment for K=9 on 19-cell hexagonal grid (57 sectors total)
    REUSE_9_PATTERN = [
        0, 1, 2,  # Cell 0 (center)
        3, 4, 5,  # Cell 1 (inner ring)
        6, 7, 8,  # Cell 2 (inner ring)
        0, 1, 2,  # Cell 3 (inner ring)
        3, 4, 5,  # Cell 4 (inner ring)
        6, 7, 8,  # Cell 5 (inner ring)
        6, 7, 8,  # Cell 6 (inner ring)
        6, 7, 8,  # Cell 7 (outer ring)
        0, 1, 2,  # Cell 8 (outer ring)
        3, 4, 5,  # Cell 9 (outer ring)
        6, 7, 8,  # Cell 10 (outer ring)
        0, 1, 2,  # Cell 11 (outer ring)
        3, 4, 5,  # Cell 12 (outer ring)
        6, 7, 8,  # Cell 13 (outer ring)
        0, 1, 2,  # Cell 14 (outer ring)
        3, 4, 5,  # Cell 15 (outer ring)
        6, 7, 8,  # Cell 16 (outer ring)
        0, 1, 2,  # Cell 17 (outer ring)
        3, 4, 5,  # Cell 18 (outer ring)
    ]

    def __init__(self, reuse_factor=1):
        assert reuse_factor in [1, 3, 9], "Reuse factor must be 1, 3, or 9."
        self.reuse_factor = reuse_factor

    def get_sector_channel(self, sector_idx):
        """
        Returns the channel assignment for a sector (integer 0 ... reuse_factor-1):
          - Reuse 1: all sectors share the same channel (0)
          - Reuse 3: hard-coded pattern (sector 0,1,2 per cell -> channel 0,1,2)
          - Reuse 9: hard-coded pattern for maximum distance between co-channel cells
        """
        if self.reuse_factor == 1:
            return 0
        elif self.reuse_factor == 3:
            return self.REUSE_3_PATTERN[sector_idx]
        elif self.reuse_factor == 9:
            return self.REUSE_9_PATTERN[sector_idx]

    def get_cochannel_sector_indices(self, target_sector, total_sectors):
        """Returns indices of all sectors using the same channel as target_sector (excludes itself)."""
        ch = self.get_sector_channel(target_sector)
        return [
            i for i in range(total_sectors)
            if i != target_sector and self.get_sector_channel(i) == ch
        ]


def build_cochannel_table(reuse_factor, num_sectors):
    """
    Returns a dict mapping sector_idx -> list of co-channel interferer indices.
    Precomputed once for all Monte Carlo snapshots (the pattern doesn't change
    between snapshots, only user positions do).
    """
    assert reuse_factor in [1, 3, 9]
    fr = FrequencyReuse(reuse_factor)

    table = {}
    for target_idx in range(num_sectors):
        table[target_idx] = fr.get_cochannel_sector_indices(target_idx, num_sectors)
    return table
