MODE_XP = {
    'pomodoro': 30,
    'deep_work': 65,
    'editing': 50,
    'countdown': 25,
    'stopwatch': 20,
}

MIN_SECONDS_FOR_XP = 300  # 5 min minimum


def xp_for_session(mode: str, elapsed_seconds: int) -> int:
    base = MODE_XP.get(mode, 20)
    minutes = elapsed_seconds // 60
    if elapsed_seconds < MIN_SECONDS_FOR_XP:
        return 0
    bonus = min(40, minutes // 10 * 5)
    streak_bonus = 5 if minutes >= 25 else 0
    return base + bonus + streak_bonus
