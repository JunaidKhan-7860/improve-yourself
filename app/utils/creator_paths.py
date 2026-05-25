"""Creator software paths — themes, missions, AI persona."""

PATHS = {
    'davinci': {
        'name': 'DaVinci Resolve',
        'icon': '◎',
        'theme': 'cyan',
        'difficulty_hint': 'Cinematic · Color · Montage',
        'description': 'Cinematic edits, gaming montages, color grading, reels & YouTube.',
        'specialization': 'khan',
        'categories': ['gaming montage', 'color grading', 'cinematic edits', 'reels editing', 'YouTube content'],
        'mentor_persona': 'professional DaVinci Resolve colorist & cinematic editor',
        'dashboard_tagline': 'Cinematic creator mode ON — color & sync dominate karo.',
    },
    'after_effects': {
        'name': 'Adobe After Effects',
        'icon': '◆',
        'theme': 'orange',
        'difficulty_hint': 'Motion · Anime · VFX',
        'description': 'Motion graphics, anime edits, typography, VFX & transitions.',
        'specialization': 'nitin',
        'categories': ['anime edits', 'typography', 'motion graphics', 'cinematic edits'],
        'mentor_persona': 'elite motion designer, VFX mentor & anime editing coach',
        'dashboard_tagline': 'Motion graphics mode — typography & VFX level up karo.',
    },
    'premiere': {
        'name': 'Premiere Pro',
        'icon': '▶',
        'theme': 'premiere',
        'difficulty_hint': 'YouTube · Commercial · Story',
        'description': 'YouTube editing, storytelling, client projects & social content.',
        'specialization': None,
        'categories': ['YouTube content', 'reels editing', 'Shorts editing', 'freelancing', 'cinematic edits'],
        'mentor_persona': 'YouTube retention editor & commercial storytelling coach',
        'dashboard_tagline': 'Premiere path — retention & client-ready edits pe focus.',
    },
    'capcut': {
        'name': 'CapCut',
        'icon': '▮',
        'theme': 'capcut',
        'difficulty_hint': 'Reels · Shorts · Mobile',
        'description': 'Mobile editing, Reels, TikTok, Shorts & fast viral content.',
        'specialization': None,
        'categories': ['reels editing', 'Shorts editing', 'YouTube content'],
        'mentor_persona': 'mobile-first Shorts & Reels growth editor',
        'dashboard_tagline': 'Fast content mode — hooks & vertical edits master karo.',
    },
    'blender': {
        'name': 'Blender',
        'icon': '⬡',
        'theme': 'blender',
        'difficulty_hint': '3D · Motion · Cinematic',
        'description': '3D motion, environments, animation & cinematic renders.',
        'specialization': 'nitin',
        'categories': ['motion graphics', 'cinematic edits'],
        'mentor_persona': '3D motion & cinematic rendering mentor',
        'dashboard_tagline': '3D cinematic path — motion & environment design.',
    },
    'mixed': {
        'name': 'Mixed Creator Path',
        'icon': '✦',
        'theme': 'mixed',
        'difficulty_hint': 'All-round Creator',
        'description': 'Multi-tool creator — edit, motion, color & growth combined.',
        'specialization': None,
        'categories': None,  # all missions
        'mentor_persona': 'full-stack creator coach across all tools',
        'dashboard_tagline': 'All-round creator OS — har skill parallel grow karo.',
    },
}

SKILL_LEVELS = {
    'beginner': {'label': 'Beginner', 'hint': 'Basics & guided missions', 'difficulty_offset': 0},
    'intermediate': {'label': 'Intermediate', 'hint': 'Standard challenges', 'difficulty_offset': 0},
    'advanced': {'label': 'Advanced', 'hint': 'Harder missions & honest critique', 'difficulty_offset': 1},
    'freelance': {'label': 'Freelancing Creator', 'hint': 'Client & income focus', 'difficulty_offset': 0},
    'agency': {'label': 'Agency Level', 'hint': 'Elite pace & premium standards', 'difficulty_offset': 2},
}

GOALS = {
    'pro_editor': 'Professional editor banna hai',
    'freelance_income': 'Freelancing se income',
    'youtube': 'YouTube grow karna hai',
    'instagram': 'Instagram page build karna',
    'motion_designer': 'Motion designer ban na',
    'cinematic': 'Cinematic editing master',
    'clients_fast': 'Jaldi clients lena hai',
}


def get_path(software: str) -> dict:
    return PATHS.get(software, PATHS['mixed'])


def mission_visible_for_user(mission, user) -> bool:
    """Filter missions by path + legacy specialization."""
    path = get_path(user.creator_software or 'mixed')
    spec = path.get('specialization')

    if mission.specialization and spec and mission.specialization != spec:
        if user.creator_software != 'mixed':
            return False

    cats = path.get('categories')
    if cats and mission.category not in cats and user.creator_software != 'mixed':
        return False

    max_diff = mission.difficulty
    skill = user.skill_level or 'beginner'
    offset = SKILL_LEVELS.get(skill, {}).get('difficulty_offset', 0)
    if offset >= 2 and max_diff < 2:
        return False  # agency users see harder pool primarily — still show all unlocked

    return True


def max_unlock_level_for_skill(skill: str) -> int:
    """Beginners see lower unlock missions first."""
    return {
        'beginner': 99,
        'intermediate': 99,
        'advanced': 99,
        'freelance': 99,
        'agency': 99,
    }.get(skill, 99)
