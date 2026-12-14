"""Подсчёт очков, жизни и рекорды. Участник №2."""
from . import storage


def update_record(scores, path, key, score):
    if score <= scores[key]:
        return
    scores[key] = score
    if storage.write_scores is None:
        return
    for difficulty, saved in storage.load_records(path).items():
        scores[difficulty] = max(saved, scores[difficulty])
    storage.write_scores(path, scores)
