MISSIONS = [
    {
        'title': 'First Montage Cut',
        'description': 'Edit a 30-second gaming montage with 3 beat-synced cuts and one speed ramp.',
        'category': 'gaming montage',
        'difficulty': 1,
        'xp_reward': 50,
        'unlock_level': 1,
        'specialization': 'khan',
    },
    {
        'title': 'Cinematic Color Pass',
        'description': 'Grade a 60-second clip in DaVinci Resolve with a teal-orange cinematic look.',
        'category': 'color grading',
        'difficulty': 2,
        'xp_reward': 75,
        'unlock_level': 2,
        'specialization': 'khan',
    },
    {
        'title': 'Reel Hook Master',
        'description': 'Create a 15-second reel with a scroll-stopping hook in the first 2 seconds.',
        'category': 'reels editing',
        'difficulty': 2,
        'xp_reward': 60,
        'unlock_level': 1,
        'specialization': None,
    },
    {
        'title': 'Anime Impact Frame',
        'description': 'Build an anime edit with impact frames, shake, and typography on a hype OST drop.',
        'category': 'anime edits',
        'difficulty': 3,
        'xp_reward': 90,
        'unlock_level': 2,
        'specialization': 'nitin',
    },
    {
        'title': 'Kinetic Typography',
        'description': 'Animate 20 words of kinetic type synced to voiceover in After Effects.',
        'category': 'typography',
        'difficulty': 2,
        'xp_reward': 70,
        'unlock_level': 2,
        'specialization': 'nitin',
    },
    {
        'title': 'Motion Intro Loop',
        'description': 'Design a 5-second motion graphics intro loop with logo reveal.',
        'category': 'motion graphics',
        'difficulty': 3,
        'xp_reward': 85,
        'unlock_level': 3,
        'specialization': 'nitin',
    },
    {
        'title': 'Cinematic B-Roll Story',
        'description': 'Cut a 45-second cinematic sequence using only B-roll with music-driven pacing.',
        'category': 'cinematic edits',
        'difficulty': 3,
        'xp_reward': 95,
        'unlock_level': 3,
        'specialization': 'khan',
    },
    {
        'title': 'Client Outreach Sprint',
        'description': 'Send 5 personalized freelance pitches to potential clients with portfolio links.',
        'category': 'freelancing',
        'difficulty': 2,
        'xp_reward': 80,
        'unlock_level': 2,
        'specialization': None,
    },
    {
        'title': 'YouTube Retention Edit',
        'description': 'Restructure a YouTube video intro to improve first-30-second retention.',
        'category': 'YouTube content',
        'difficulty': 2,
        'xp_reward': 65,
        'unlock_level': 2,
        'specialization': None,
    },
    {
        'title': 'Shorts Velocity Cut',
        'description': 'Deliver a vertical Short with 8+ cuts in 20 seconds and bold captions.',
        'category': 'Shorts editing',
        'difficulty': 2,
        'xp_reward': 55,
        'unlock_level': 1,
        'specialization': None,
    },
]


def seed_missions():
    from app.extensions import db
    from app.models import Mission

    if Mission.query.first():
        return

    for data in MISSIONS:
        db.session.add(Mission(**data))

    db.session.commit()


RARITIES = ['common', 'common', 'rare', 'rare', 'epic', 'epic', 'legendary', 'rare', 'common', 'common']


def apply_rarities():
    from app.models import Mission

    missions = Mission.query.order_by(Mission.id).all()
    for i, m in enumerate(missions):
        if not m.rarity or m.rarity == 'common':
            m.rarity = RARITIES[i % len(RARITIES)]
    from app.extensions import db
    db.session.commit()
