import json
import os
import re

from flask import current_app

from app.models.mission import (
    STATUS_COMPLETED,
    STATUS_PENDING_REVIEW,
    STATUS_REJECTED,
    STATUS_REVISION,
)
from app.services.ai.factory import get_provider
from app.services.ai.prompts import MISSION_REVIEW_SYSTEM
from app.services.uploads import absolute_path, file_category


CATEGORY_HINTS = {
    'gaming montage': ['game', 'montage', 'kill', 'clip', 'frag'],
    'color grading': ['grade', 'color', 'resolve', 'lut', 'cinema'],
    'reels editing': ['reel', 'short', 'vertical', 'hook'],
    'anime edits': ['anime', 'amv', 'impact', 'shake'],
    'typography': ['type', 'text', 'kinetic', 'font'],
    'motion graphics': ['motion', 'logo', 'intro', 'ae'],
    'cinematic edits': ['cinematic', 'broll', 'film'],
    'freelancing': ['pitch', 'client', 'email', 'proposal'],
    'YouTube content': ['youtube', 'retention', 'thumbnail'],
    'Shorts editing': ['shorts', 'vertical', 'caption'],
}


def _heuristic_review(mission, filename: str, file_path: str, file_size: int, file_type: str) -> dict:
    score = 35
    notes = []
    name_lower = filename.lower()

    if file_size < 5_000:
        notes.append('File size is very small — proof may be incomplete.')
        score -= 10
    elif file_size > 30_000:
        score += 15
        notes.append('Valid deliverable file size detected.')

    if file_type in ('image', 'video'):
        score += 20
        notes.append(f'{file_type.title()} proof format accepted.')
    elif file_type == 'project':
        score += 25
        notes.append('Project file upload — strong proof of active work.')
    elif file_type == 'archive':
        score += 18
        notes.append('Archive upload — verify exports are inside.')

    hints = CATEGORY_HINTS.get(mission.category, [])
    if any(h in name_lower for h in hints):
        score += 12
        notes.append('Filename aligns with mission category.')

    software = ['resolve', 'premiere', 'after effects', 'aftereffects', 'capcut', 'davinci', 'ae', 'prproj', 'aep', 'drp']
    if any(s in name_lower for s in software) or file_type == 'project':
        score += 15
        notes.append('Editing software / project evidence detected.')

    # Image dimension check
    if file_type == 'image' and os.path.isfile(file_path):
        try:
            from PIL import Image
            with Image.open(file_path) as img:
                w, h = img.size
                if w >= 800 and h >= 450:
                    score += 10
                    notes.append('Screenshot resolution sufficient for review.')
                else:
                    notes.append('Screenshot resolution is low — submit a full timeline or export frame.')
        except ImportError:
            pass
        except Exception:
            notes.append('Could not parse image — ensure file is not corrupted.')

    score = max(0, min(100, score))

    if score >= 72:
        status = STATUS_COMPLETED
        verdict = 'approved'
        feedback = (
            f"Approved — solid proof for **{mission.title}**. "
            + ' '.join(notes[:3])
            + f" Mission cleared. +{mission.xp_reward} XP earned."
        )
    elif score >= 52:
        status = STATUS_REVISION
        verdict = 'revision_requested'
        feedback = (
            "Revision requested. You're close — "
            + (notes[0] if notes else 'Submit a clearer screenshot or export showing your timeline/edit.')
            + " Re-upload with timeline visible or export preview."
        )
    else:
        status = STATUS_REJECTED
        verdict = 'rejected'
        feedback = (
            "Rejected — proof doesn't meet mission requirements yet. "
            + ' '.join(notes[:2])
            + f" Show your edit timeline, export, or project file related to: {mission.description[:120]}"
        )

    return {
        'score': score,
        'status': status,
        'verdict': verdict,
        'feedback': feedback,
        'notes': notes,
    }


def _llm_review(mission, filename: str, file_type: str, file_size: int, heuristic: dict) -> dict:
    provider = get_provider()
    if provider.name == 'local':
        return heuristic

    prompt = (
        f"Mission: {mission.title}\nCategory: {mission.category}\n"
        f"Description: {mission.description}\n"
        f"File: {filename} ({file_type}, {file_size} bytes)\n"
        f"Heuristic score: {heuristic['score']}\n"
        f"Notes: {heuristic['notes']}"
    )
    try:
        raw = provider.complete(MISSION_REVIEW_SYSTEM, [{'role': 'user', 'content': prompt}], max_tokens=400)
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            data = json.loads(match.group())
            verdict = data.get('status', 'revision_requested')
            status_map = {
                'approved': STATUS_COMPLETED,
                'revision_requested': STATUS_REVISION,
                'rejected': STATUS_REJECTED,
            }
            return {
                'score': int(data.get('score', heuristic['score'])),
                'status': status_map.get(verdict, STATUS_REVISION),
                'verdict': verdict,
                'feedback': data.get('feedback', heuristic['feedback']),
                'notes': heuristic['notes'],
            }
    except Exception:
        pass
    return heuristic


def review_mission_submission(mission, filename: str, relative_path: str, file_size: int) -> dict:
    path = absolute_path(relative_path)
    ftype = file_category(filename)
    heuristic = _heuristic_review(mission, filename, path, file_size, ftype)

    if current_app.config.get('OPENAI_API_KEY') and current_app.config.get('AI_PROVIDER') == 'openai':
        try:
            result = _llm_review(mission, filename, ftype, file_size, heuristic)
            # Fix status_map typo - I had a bug
            return result
        except Exception:
            pass
    return heuristic
