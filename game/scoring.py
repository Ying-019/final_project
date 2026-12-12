"""計算各科考試成績與學期總成績。"""

from collections.abc import Iterable
from decimal import Decimal

from . import constants
from .data_loader import load_game_data
from .models import Professor
from .rules import is_maxed
from .state import GameState


def _weighted_base_score(professor: Professor) -> Decimal:
    return Decimal(professor.base_exam_score) * professor.exam_score_multiplier


def exam_score(state: GameState, professor: Professor) -> Decimal:
    """計算單科考試成績，最高為 100 分。"""
    maximum = Decimal(constants.MAX_EXAM_SCORE)
    if is_maxed(state, constants.INTELLIGENCE):
        return maximum
    return min(maximum, _weighted_base_score(professor) + state.stats[constants.INTELLIGENCE])


def average_base_score(professors: Iterable[Professor]) -> Decimal:
    """先對每科的加權基準成績封頂，再計算平均。"""
    professors = tuple(professors)
    if not professors:
        raise ValueError("至少需要一位教授才能計算基準成績平均")
    maximum = Decimal(constants.MAX_EXAM_SCORE)
    return sum(min(maximum, _weighted_base_score(professor)) for professor in professors) / len(professors)


def semester_score(
    state: GameState, *, professors: Iterable[Professor] | None = None
) -> Decimal:
    """使用目前版的單一好感度作為學期公式的平均好感度。"""
    intelligence = state.stats[constants.INTELLIGENCE]
    if is_maxed(state, constants.INTELLIGENCE):
        exam_component = Decimal(constants.MAX_EXAM_SCORE)
    else:
        if professors is None:
            professors = load_game_data()["professors"]
        exam_component = average_base_score(professors)

    total = state.affection + intelligence + exam_component * constants.EXAM_SCORE_WEIGHT
    return min(Decimal(constants.MAX_SEMESTER_SCORE), total)
