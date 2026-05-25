RANKS = [
    (0, 'Rookie Editor'),
    (150, 'Grind Soldier'),
    (400, 'Motion Hunter'),
    (800, 'Cinematic Creator'),
    (1500, 'Elite Creator'),
    (2500, 'Client Slayer'),
    (4000, 'Ascended Editor'),
]

XP_PER_LEVEL = 100


def rank_for_xp(xp: int) -> str:
    name = RANKS[0][1]
    for threshold, rank_name in RANKS:
        if xp >= threshold:
            name = rank_name
    return name


def xp_to_level(xp: int) -> int:
    return max(1, xp // XP_PER_LEVEL + 1)


def xp_progress_in_level(xp: int) -> tuple[int, int]:
    """Return (current_in_level, needed_for_next)."""
    remainder = xp % XP_PER_LEVEL
    return remainder, XP_PER_LEVEL
