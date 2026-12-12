"""依學期成績、最終能力與劇情旗標產生結局。"""

from collections.abc import Iterable, Mapping
from decimal import Decimal
from typing import TypedDict

from .constants import FITNESS, ROMANCE, SOCIAL
from .data_loader import load_game_data
from .models import EndingData, Number, Professor
from .scoring import semester_score
from .state import GameState


class EndingResult(TypedDict):
    score: Decimal
    academic_tier: str
    academic_label: str
    comment: str
    labels: list[str]
    stats: dict[str, Number]


def _find_tier(value: Number, tiers: Mapping[str, Mapping[str, Number | str]]) -> str:
    for name, bounds in tiers.items():
        lower = bounds.get("min_inclusive")
        upper = bounds.get("max_exclusive")
        if lower is not None and value < lower:
            continue
        if upper is None or value < upper:
            return name
    raise ValueError(f"數值 {value} 未落在任何級別")


def academic_tier(score: Number, *, ending: EndingData | None = None) -> str:
    """回傳學業分級鍵 honors、pass 或 retake。"""
    if ending is None:
        ending = load_game_data()["ending"]
    return _find_tier(score, ending.academic_tiers)


def stat_tier(
    value: Number, *, stat: str = SOCIAL, ending: EndingData | None = None
) -> str:
    """回傳社交或體魄的分級鍵 high、medium 或 low。"""
    if ending is None:
        ending = load_game_data()["ending"]
    return _find_tier(value, ending.stat_tiers[stat])


def get_comment(
    academic: str, social: str, fitness: str, *, ending: EndingData | None = None
) -> str:
    """依三個分級鍵取得結局評語。"""
    if ending is None:
        ending = load_game_data()["ending"]
    return ending.comments[academic][social][fitness]


def get_labels(state: GameState, *, ending: EndingData | None = None) -> list[str]:
    """取得社交滿分與聖誕魔咒相關的結局標籤。"""
    if ending is None:
        ending = load_game_data()["ending"]
    labels = []
    social = ending.labels[SOCIAL]
    if state.stats[SOCIAL] == social["value"]:
        labels.append(str(social["label"]))

    romance = ending.labels[ROMANCE]
    broke_curse = state.flags.get(str(romance["flag"]), False)
    labels.append(str(romance["when_true"] if broke_curse else romance["when_false"]))
    return labels


def build_ending(
    state: GameState, *, ending: EndingData | None = None,
    professors: Iterable[Professor] | None = None,
) -> EndingResult:
    """計算學期成績並回傳結局與最終能力值的快照。"""
    if ending is None or professors is None:
        data = load_game_data()
        if ending is None:
            ending = data["ending"]
        if professors is None:
            professors = data["professors"]

    score = semester_score(state, professors=professors)
    academic = academic_tier(score, ending=ending)
    social = stat_tier(state.stats[SOCIAL], ending=ending)
    fitness = stat_tier(state.stats[FITNESS], stat=FITNESS, ending=ending)
    return {
        "score": score,
        "academic_tier": academic,
        "academic_label": str(ending.academic_tiers[academic]["label"]),
        "comment": get_comment(academic, social, fitness, ending=ending),
        "labels": get_labels(state, ending=ending),
        "stats": state.stats.copy(),
    }
