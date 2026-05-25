"""High-quality local coach — natural tone, context-aware, tool-specific."""

import random
import re

from app.services.ai.providers.base import AIProvider

OPENERS = [
    "Alright, let's break this down.",
    "Here's what I'd focus on as your creative director.",
    "Real talk from the editing room:",
    "I've seen hundreds of creators at your stage — here's the move.",
    "Let's level this up strategically.",
]

TOOL_KNOWLEDGE = {
    'resolve': (
        "In DaVinci Resolve: work serial nodes for exposure, parallel for the look, "
        "layer mixer for skin. Use timeline proxy mode while cutting, then relink for grade."
    ),
    'premiere': (
        "In Premiere: nest complex sequences, use adjustment layers for grades, "
        "and map J/K/L muscle memory until it's automatic. Export via Media Encoder with a master preset."
    ),
    'after effects': (
        "In After Effects: precomp everything, motion blur on, ease via graph editor — "
        "never leave spatial interpolation linear on hero moves."
    ),
    'capcut': (
        "CapCut for Shorts: template your caption style, beat markers first, "
        "then layer B-roll — don't let effects outpace story."
    ),
    'photoshop': (
        "For thumbnails: one face, one verb, high contrast subject vs background. "
        "Test at 10% zoom — if it vanishes, hierarchy failed."
    ),
    'blender': (
        "Blender basics for editors: understand camera + lighting before materials. "
        "Use for 3D text and product shots, not full CGI unless that's your niche."
    ),
}

TOPIC_ADVICE = {
    'pacing': [
        "Your pacing becomes weak in the middle when shots hold too long without narrative purpose.",
        "Tighten the bridge between hook and payoff — viewers drop when energy flatlines at 40–55%.",
    ],
    'transition': [
        "The transitions are overused — if every cut spins or zooms, nothing feels special.",
        "Use hard cuts for 80% of energy; save fancy transitions for chapter shifts only.",
    ],
    'sync': [
        "Your sync cuts need stronger impact — land on the transient, not after it.",
        "Offset video 1–2 frames earlier than you think; perception lags behind audio.",
    ],
    'thumbnail': [
        "Your thumbnails lack visual hierarchy — one subject, one emotion, max three words.",
        "Face + contrast + curiosity gap beats clever design every time on YouTube.",
    ],
    'color': [
        "Your color grading lacks depth separation — crush shadows slightly, roll off highlights, "
        "then separate skin with a qualified hue vs background.",
    ],
    'retention': [
        "Retention editing: open loops in the first 8 seconds, close them after value is delivered.",
        "Pattern interrupt every 45–90s on long form — new angle, graphic, or tone shift.",
    ],
    'montage': [
        "Montage structure: strongest clip first, second-strongest last, build in the middle.",
        "Audio leads — map impacts before you touch speed ramps.",
    ],
    'anime': [
        "Anime edits: impact frame + 3-frame flash + micro shake beats generic zoom every time.",
        "Type should hit syllable stress, not just appear on beat.",
    ],
    'freelance': [
        "Freelance: niche your offer ('30s Valorant montages for streamers under 10k'). "
        "Pitch with one relevant sample + fixed turnaround + clear price.",
    ],
    'burnout': [
        "Burnout signal: you're consuming more than shipping. Cut inputs 48h, ship one small export.",
        "Discipline is a system — lower the bar, keep the streak, rebuild volume slowly.",
    ],
    'money': [
        "Monetize in layers: retainers first, productized packages second, courses last.",
        "Raise rates when clients refer you without asking for a discount.",
    ],
}


def _detect_topics(text: str) -> list[str]:
    t = text.lower()
    keys = []
    mapping = {
        'pacing': ['pace', 'pacing', 'slow', 'drag'],
        'transition': ['transition', 'wipe', 'zoom transition'],
        'sync': ['sync', 'beat', 'music sync'],
        'thumbnail': ['thumbnail', 'packaging', 'title'],
        'color': ['color', 'grade', 'grading', 'lut'],
        'retention': ['retention', 'youtube', 'watch time'],
        'montage': ['montage', 'gaming', 'highlight'],
        'anime': ['anime', 'amv'],
        'freelance': ['client', 'freelance', 'pitch'],
        'burnout': ['burnout', 'tired', 'quit', 'overwhelmed'],
        'money': ['money', 'income', 'monetize', 'earn'],
    }
    for key, words in mapping.items():
        if any(w in t for w in words):
            keys.append(key)
    return keys or ['retention']


def _detect_tools(text: str) -> list[str]:
    t = text.lower()
    found = []
    for tool in TOOL_KNOWLEDGE:
        if tool in t or tool.replace(' ', '') in t.replace(' ', ''):
            found.append(tool)
    aliases = {
        'davinci': 'resolve',
        'ae': 'after effects',
        'pr': 'premiere',
        'pp': 'premiere',
    }
    for alias, tool in aliases.items():
        if alias in t and tool not in found:
            found.append(tool)
    return found


class LocalCoachProvider(AIProvider):
    name = 'local'

    def complete(self, system_prompt: str, messages: list[dict], max_tokens: int = 800) -> str:
        last_user = ''
        for m in reversed(messages):
            if m.get('role') == 'user':
                last_user = m.get('content', '')
                break

        topics = _detect_topics(last_user)
        tools = _detect_tools(last_user)
        spec_hint = ''
        if 'KHAN' in system_prompt:
            spec_hint = "On your cinematic/gaming path, prioritize contrast, sync aggression, and Resolve color science."
        elif 'NITIN' in system_prompt:
            spec_hint = "On your anime/motion path, prioritize impact typography, rhythm, and AE motion systems."

        parts = [random.choice(OPENERS)]

        # Context callback
        if len(messages) >= 4:
            parts.append("Picking up from our thread — ")

        advice = TOPIC_ADVICE.get(topics[0], TOPIC_ADVICE['retention'])
        parts.append(random.choice(advice))

        if len(topics) > 1:
            extra = TOPIC_ADVICE.get(topics[1], [])
            if extra:
                parts.append(random.choice(extra))

        for tool in tools[:2]:
            parts.append(TOOL_KNOWLEDGE.get(tool, ''))

        if spec_hint:
            parts.append(spec_hint)

        # Action step
        parts.append(
            "\n**Next move:** 45 minute block le, ek deliverable export kar pehle polish se pehle. "
            "Jo edit kar raha hai woh bata — roadmap aur tight karunga."
        )

        text = ' '.join(p for p in parts if p)
        # Light human imperfections
        text = re.sub(r'\s+', ' ', text).strip()
        return text
