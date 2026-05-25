"""Knowledge-driven creator mentor — real contextual guidance without external API."""

TOPICS = {
    'edit': (
        'Structure every edit around emotion first, rhythm second. '
        'Cut on breaths, impacts, and eyebrow raises — not random beat ticks. '
        'For montages: hook in 1.5s, peak at 60%, outro with brand stamp.'
    ),
    'montage': (
        'Gaming montages win when audio leads visuals. Map kills to downbeats, '
        'use speed ramps sparingly (max 2 per 30s), and end on your strongest clip.'
    ),
    'color': (
        'Cinematic grade workflow: balance → contrast → skin tone isolation → look LUT at 30-40%. '
        'Protect highlights on neon scenes; lift shadows with teal, push mids toward orange.'
    ),
    'anime': (
        'Anime edits live on impact frames + shake + type. Hit the drop with a 3-frame flash, '
        'scale punch 105→100, and sync kanji/English type to syllable stress.'
    ),
    'motion': (
        'Motion graphics: one hero element, one accent, one camera move. '
        'Ease everything — linear motion reads cheap. Hold 12 frames on logo reveal.'
    ),
    'typography': (
        'Kinetic type needs hierarchy: verb largest, context smaller, color encodes meaning. '
        'Never animate more than 2 lines simultaneously on mobile.'
    ),
    'youtube': (
        'YouTube growth = packaging + retention. Title/thumbnail promise one outcome; '
        'first 30s must deliver proof. Pattern interrupt every 45-90s on long form.'
    ),
    'shorts': (
        'Shorts: vertical safe zone, captions always on, new visual every 1.5-2.5s. '
        'Loop the last frame to the first when possible for rewatches.'
    ),
    'instagram': (
        'Instagram Reels: post 4-7x/week, reuse hooks that hit 3s retention. '
        'Carousel for depth, Reels for reach. CTA in caption, not on screen clutter.'
    ),
    'freelance': (
        'Client hunting: niche down (e.g. "valorant montage editors for streamers under 10k"). '
        'Send 3-line pitch + 1 relevant sample + clear price anchor. Follow up once at 48h.'
    ),
    'client': (
        'Treat revisions as scope control: 2 rounds included, then hourly. '
        'Deliver proxies fast, polish last — clients trust momentum.'
    ),
    'money': (
        'Stack income: retainers > one-offs. Productize a "48h montage package" with fixed deliverables. '
        'Raise prices when turnaround is consistently under 24h.'
    ),
    'productivity': (
        'Creator productivity: time-block deep edit (90min), admin (30min), outreach (30min). '
        'No new project starts until current timeline exports.'
    ),
    'discipline': (
        'Discipline beats motivation. Ship daily: one export, one outreach, one skill rep. '
        'Streaks compound — your dashboard streak is your contract with future you.'
    ),
    'mindset': (
        'Elite creators iterate in public. Bad edit shipped > perfect edit in drafts. '
        'Compare against yesterday\'s you, not someone else\'s highlight reel.'
    ),
    'resolve': (
        'DaVinci Resolve: learn nodes not presets. Serial node for exposure, parallel for look, '
        'layer for skin. Cache color, edit in optimized media.'
    ),
    'after effects': (
        'After Effects: precomp aggressively, motion blur on, collapse transformations when parenting. '
        'Render via Media Encoder with ProRes master, H.264 delivery.'
    ),
}

DEFAULT = (
    'I\'m your Creator Mentor — ask about editing, freelancing, YouTube, Shorts, '
    'color, anime, motion, productivity, or mindset. What are you working on today?'
)

SPECIALIZATION_TIPS = {
    'khan': 'KHAN path: push cinematic contrast, gaming sync cuts, and Resolve color science.',
    'nitin': 'NITIN path: master impact typography, anime pacing, and AE motion systems.',
}


def generate_reply(user_message: str, specialization: str) -> str:
    text = user_message.lower()
    matched = []

    for keyword, advice in TOPICS.items():
        if keyword in text:
            matched.append(advice)

    if not matched:
        spec_tip = SPECIALIZATION_TIPS.get(specialization, '')
        return f'{DEFAULT}\n\n{spec_tip}'.strip()

    reply = matched[0]
    if len(matched) > 1:
        reply += '\n\nAlso: ' + matched[1][:200]
    return reply
