from app.models import MentorMessage
from app.services.ai.factory import get_provider
from app.services.ai.prompts import COACH_SYSTEM


def build_system_prompt(user) -> str:
    path = user.path_config if user else {}
    rank = user.rank_name if user else 'Rookie Editor'
    skill = user.skill_label if user else 'Beginner'
    goal = user.goal_label if user else 'Creator growth'
    persona = path.get('mentor_persona', 'elite creator coach')

    return (
        f"{COACH_SYSTEM}\n\n"
        f"Creator: {user.username if user else 'Guest'}\n"
        f"Software path: {path.get('name', 'Mixed')}\n"
        f"Skill level: {skill}\n"
        f"Main goal: {goal}\n"
        f"Rank: {rank} · Level {user.level if user else 1} · {user.xp if user else 0} XP\n"
        f"You are their {persona}.\n"
        f"LANGUAGE: Reply in natural professional Hinglish (mix Hindi+English like Indian creators). "
        f"Motivational, direct, premium — no cringe memes, no pure formal Hindi.\n"
    )


def history_to_messages(user_id: int, limit: int = 12) -> list[dict]:
    rows = (
        MentorMessage.query.filter_by(user_id=user_id)
        .order_by(MentorMessage.created_at.desc())
        .limit(limit)
        .all()
    )
    rows.reverse()
    return [{'role': r.role, 'content': r.content} for r in rows]


def generate_coach_reply(user, user_message: str) -> str:
    messages = history_to_messages(user.id)
    messages.append({'role': 'user', 'content': user_message})
    provider = get_provider()
    try:
        return provider.complete(build_system_prompt(user), messages)
    except Exception:
        from app.services.ai.providers.local import LocalCoachProvider
        return LocalCoachProvider().complete(build_system_prompt(user), messages)


def stream_coach_reply(user, user_message: str):
    messages = history_to_messages(user.id)
    messages.append({'role': 'user', 'content': user_message})
    provider = get_provider()
    system = build_system_prompt(user)
    try:
        yield from provider.stream(system, messages)
    except Exception:
        from app.services.ai.providers.local import LocalCoachProvider
        text = LocalCoachProvider().complete(system, messages)
        chunk = ''
        for word in text.split(' '):
            chunk += word + ' '
            if len(chunk) > 24:
                yield chunk
                chunk = ''
        if chunk:
            yield chunk
