import random
from datetime import datetime, date, timedelta

from app.extensions import db
from app.models import Mission, User, UserMission, STATUS_NOT_STARTED
from app.utils.creator_paths import get_path, mission_visible_for_user
from app.utils.notifications import notify

CATEGORY_TEMPLATES = {
    'gaming montage': [
        'Build a 25-second montage with 3 beat-sync cuts and a final impact frame.',
        'Edit a kill montage with punchy transitions, energy spikes, and clean pacing.',
    ],
    'color grading': [
        'Grade a 15-second clip with cinematic teal-orange separation and skin tone polish.',
        'Create a moody grade with deep shadows, subtle highlights, and a clean finish.',
    ],
    'reels editing': [
        'Trim a 20-second reel to lock the first 3 seconds and keep rapid story flow.',
        'Build a vertical social reel with 5 quick hook shots and one narrative beat.',
    ],
    'anime edits': [
        'Craft an anime edit with 4 impact frames, motion blur, and synced audio hits.',
        'Compose a hype anime cut with typography flashes and tempo-driven pacing.',
    ],
    'typography': [
        'Animate 15 words of dynamic type that accent the beat and story direction.',
        'Design kinetic text for a quick promo with readable hierarchy and motion contrast.',
    ],
    'motion graphics': [
        'Create a 5-second motion loop with logo reveal and clean easing.',
        'Animate a lower-third graphic with smooth entrance and bold style.',
    ],
    'cinematic edits': [
        'Build a 12-second cinematic scene edit using B-roll, sound design, and grading.',
        'Cut a short cinematic sequence that highlights story beats and visual rhythm.',
    ],
    'freelancing': [
        'Draft a freelancer pitch for a cinematic edit service with clear deliverables.',
        'Build a client-ready project brief with pricing, timeline, and service value.',
    ],
    'YouTube content': [
        'Restructure an intro to hook viewers inside the first 6 seconds.',
        'Plan a YouTube edit that keeps retention high for the first 30 seconds.',
    ],
    'Shorts editing': [
        'Deliver a vertical short with strong rhythm and a bold caption style.',
        'Create a 20-second short with fast cuts, rapid energy, and pacing control.',
    ],
    'DaVinci Resolve': [
        'Solve a color balance challenge and export a crisp cinematic clip.',
        'Use node-based grading to shape skin tones and mood in one shot.',
    ],
    'After Effects': [
        'Build a short motion graphic scene with shape layers and text animation.',
        'Animate a small VFX reveal using precomps and smooth easing.',
    ],
    'Premiere Pro': [
        'Assemble a client-ready edit with punchy cuts and clean audio mixing.',
        'Build a story-driven video edit with rhythm edits and visual anchors.',
    ],
    'CapCut': [
        'Create a mobile-first vertical cut with tempo edits and caption design.',
        'Produce a fast social edit with simple transitions and strong hook energy.',
    ],
    'Blender': [
        'Setup a cinematic camera move and render a polished motion clip.',
        'Create a 3D title scene with lighting and smooth animation timing.',
    ],
    'productivity': [
        'Plan your next creator session into a 90-minute sprint with one deliverable.',
        'Build a task list for a focused editing block and commit to a final export.',
    ],
    'sound sync': [
        'Sync visuals to the beat and polish the audio match with motion accents.',
        'Cut a short sequence around sound design hits for better rhythm.',
    ],
    'transitions': [
        'Use 3 clean transitions in a short edit without losing storytelling clarity.',
        'Make a transition sequence where every cut feels motivated by the beat.',
    ],
    'storytelling': [
        'Edit a short video that communicates a clear beginning, middle, and end.',
        'Shape a story arc inside 30 seconds using character, conflict, and resolution.',
    ],
}

MISSION_TYPES = ['daily', 'weekly', 'elite', 'trending', 'emergency', 'comeback', 'practice', 'industry']

STREAK_MESSAGES = {
    'comeback': 'Missed your daily grind? Comeback mission ready — reset and regain momentum.',
}

def _next_day_reset() -> datetime:
    now = datetime.utcnow()
    tomorrow = now + timedelta(days=1)
    return datetime(tomorrow.year, tomorrow.month, tomorrow.day)


def _next_week_reset() -> datetime:
    now = datetime.utcnow()
    weekday = now.weekday()
    delta = 7 - weekday if weekday != 0 else 7
    target = now + timedelta(days=delta)
    return datetime(target.year, target.month, target.day)


def _rarity_for_difficulty(difficulty: int) -> str:
    if difficulty <= 1:
        return 'common'
    if difficulty == 2:
        return 'rare'
    if difficulty == 3:
        return 'epic'
    return 'legendary'


def _build_title(category: str, mission_type: str, theme: str) -> str:
    return f'{theme} — {category.title()} {mission_type.title()}'.replace('  ', ' ')


def _build_description(category: str, theme: str, user_goal: str) -> str:
    choices = CATEGORY_TEMPLATES.get(category, [])
    base = random.choice(choices) if choices else theme
    return f'{base} Focus on {user_goal} and clean execution with real creator discipline.'


def _difficulty_for_user(user: User, base: int = 1) -> int:
    skill = (user.skill_level or 'beginner').lower()
    if skill == 'beginner':
        return max(1, base)
    if skill == 'intermediate':
        return min(3, base + 1)
    if skill == 'advanced':
        return min(4, base + 1)
    if skill == 'agency':
        return min(5, base + 2)
    return base


def _choose_categories(user: User, count: int):
    path = get_path(user.creator_software or 'mixed')
    base_categories = path.get('categories') or list(CATEGORY_TEMPLATES.keys())
    completed = {}
    for um in user.missions:
        if um.completed and um.mission and um.mission.category:
            completed[um.mission.category] = completed.get(um.mission.category, 0) + 1

    categories = sorted(
        base_categories,
        key=lambda cat: (completed.get(cat, 0), random.random()),
    )
    if len(categories) < count:
        extras = [c for c in CATEGORY_TEMPLATES if c not in categories]
        categories += extras
    return categories[:count]


def _should_show_generated(user: User, mission_type: str) -> bool:
    if mission_type == 'weekly':
        return True
    if mission_type == 'daily':
        return True
    return True


def _create_mission(user: User, mission_type: str, category: str, template_index: int) -> Mission:
    title_theme = {
        'daily': 'Daily Drill',
        'weekly': 'Weekly Challenge',
        'elite': 'Elite Trial',
        'trending': 'Trending Edge',
        'emergency': 'Emergency Grind',
        'comeback': 'Comeback Reset',
        'practice': 'Practice Sprint',
        'industry': 'Industry Drill',
    }.get(mission_type, 'Creator Task')

    theme = random.choice([
        'Sharpen pacing', 'Upgrade motion', 'Build retention', 'Polish edit', 'Boss the brief'
    ])
    difficulty_base = random.randint(1, 3)
    difficulty = _difficulty_for_user(user, difficulty_base)
    xp = 30 + difficulty * 20
    mission_type_label = mission_type
    refresh = 'daily' if mission_type == 'daily' else 'weekly' if mission_type == 'weekly' else 'none'
    expires_at = None
    if refresh == 'daily':
        expires_at = _next_day_reset()
    elif refresh == 'weekly':
        expires_at = _next_week_reset()
    elif mission_type == 'practice':
        expires_at = datetime.utcnow() + timedelta(days=2)

    path_config = get_path(user.creator_software or 'mixed')
    lock_spec = path_config.get('specialization') if mission_type in {'elite', 'trending', 'industry'} else None

    mission = Mission(
        title=_build_title(category, mission_type_label, title_theme),
        description=_build_description(category, theme, user.creator_goal or 'creator growth'),
        category=category,
        difficulty=difficulty,
        xp_reward=xp,
        unlock_level=max(1, user.level - 1),
        unlock_xp=0,
        unlock_required_missions=0,
        unlock_streak=0,
        unlock_specialization=lock_spec,
        specialization=lock_spec,
        rarity=_rarity_for_difficulty(difficulty),
        mission_type=mission_type,
        refresh_interval=refresh,
        generated=True,
        expires_at=expires_at,
        created_at=datetime.utcnow(),
    )
    db.session.add(mission)
    db.session.flush()
    return mission


def _create_user_mission(user: User, mission: Mission):
    um = UserMission(
        user_id=user.id,
        mission_id=mission.id,
        status=STATUS_NOT_STARTED,
        assigned_at=datetime.utcnow(),
    )
    db.session.add(um)
    return um


def _assignment_count(user: User, mission_type: str, days: int = 0):
    query = UserMission.query.join(Mission).filter(
        UserMission.user_id == user.id,
        Mission.mission_type == mission_type,
    )
    if days:
        cutoff = datetime.utcnow() - timedelta(days=days)
        query = query.filter(UserMission.assigned_at >= cutoff)
    return query.count()


def generate_practice_missions(user: User, count: int = 6) -> int:
    categories = _choose_categories(user, count)
    created = 0
    for idx, category in enumerate(categories):
        mission = _create_mission(user, 'practice', category, idx)
        _create_user_mission(user, mission)
        created += 1
    db.session.commit()
    notify(user, 'Extra missions ready', f'{created} new practice missions generated for your creator grind.')
    return created


def ensure_user_mission_progression(user: User):
    today = date.today()
    daily_assigned = UserMission.query.join(Mission).filter(
        UserMission.user_id == user.id,
        Mission.mission_type == 'daily',
        UserMission.assigned_at >= datetime(today.year, today.month, today.day),
    ).count()

    weekly_assigned = UserMission.query.join(Mission).filter(
        UserMission.user_id == user.id,
        Mission.mission_type == 'weekly',
        UserMission.assigned_at >= datetime.utcnow() - timedelta(days=7),
    ).count()

    if daily_assigned < 20:
        categories = _choose_categories(user, 20 - daily_assigned)
        for idx, category in enumerate(categories):
            mission = _create_mission(user, 'daily', category, idx)
            _create_user_mission(user, mission)

    if weekly_assigned < 7:
        categories = _choose_categories(user, 7 - weekly_assigned)
        for idx, category in enumerate(categories):
            mission = _create_mission(user, 'weekly', category, idx)

    db.session.commit()


def seed_creator_profiles():
    profiles = [
        {
            'username': 'KHAN',
            'email': 'khan@creatoros.local',
            'password': 'khanjunaid7860',
            'creator_software': 'davinci',
            'skill_level': 'advanced',
            'creator_goal': 'cinematic',
            'onboarding_completed': True,
        },
        {
            'username': 'NITIN',
            'email': 'nitin@creatoros.local',
            'password': 'nitin123',
            'creator_software': 'after_effects',
            'skill_level': 'advanced',
            'creator_goal': 'motion_designer',
            'onboarding_completed': True,
        },
    ]

    for profile in profiles:
        existing = User.query.filter_by(username=profile['username']).first()
        if existing:
            existing.email = profile['email']
            existing.creator_software = profile['creator_software']
            existing.skill_level = profile['skill_level']
            existing.creator_goal = profile['creator_goal']
            existing.onboarding_completed = profile['onboarding_completed']
            existing.specialization = 'khan' if profile['username'] == 'KHAN' else 'nitin'
            existing.set_password(profile['password'])
            continue
        user = User(
            username=profile['username'],
            email=profile['email'],
            creator_software=profile['creator_software'],
            skill_level=profile['skill_level'],
            creator_goal=profile['creator_goal'],
            onboarding_completed=profile['onboarding_completed'],
            xp=0,
            specialization='khan' if profile['username'] == 'KHAN' else 'nitin',
        )
        user.set_password(profile['password'])
        db.session.add(user)
    db.session.commit()
