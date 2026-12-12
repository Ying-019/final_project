"""能力值、教授好感度與大事件成功率的核心規則。"""

from collections.abc import Mapping
from decimal import Decimal
from typing import Literal

from . import constants
from .models import Choice, Number, Student
from .state import GameState


def clamp(value: Number, lo: Number, hi: Number) -> Number:
    """將數值限制在指定範圍內。"""
    return min(max(value, lo), hi)


def apply_multiplier(stat: str, delta: Number, student: Student) -> Number:
    """套用角色對事件變動量的倍率，保留小數。"""
    return delta * student.event_multipliers.get(stat, 1)


def apply_stat_changes(
    state: GameState,
    changes: Mapping[str, Number | Literal["MAX"]],
    use_multiplier: bool = True,
) -> dict[str, Number]:
    """更新狀態，回傳各欄位封頂或封底後的實際變動量。"""
    updated = {}
    actual_changes = {}
    for stat, delta in changes.items():
        if stat == constants.PROFESSOR_AFFECTION:
            previous = state.affection
            lo, hi = constants.AFFECTION_MIN, constants.AFFECTION_MAX
        else:
            previous = state.stats[stat]
            lo, hi = constants.STAT_MIN, constants.STAT_MAX

        if delta == "MAX":
            if stat not in constants.STAT_NAMES:
                raise ValueError("MAX 只能用於四項能力")
            current = hi
        else:
            adjusted = apply_multiplier(stat, delta, state.student) if use_multiplier else delta
            current = clamp(previous + adjusted, lo, hi)
        updated[stat] = current
        actual_changes[stat] = current - previous

    for stat, current in updated.items():
        if stat == constants.PROFESSOR_AFFECTION:
            state.affection = current
        else:
            state.stats[stat] = current
    return actual_changes


def is_maxed(state: GameState, stat: str) -> bool:
    """判斷能力或好感度目前是否達到上限。"""
    if stat == constants.PROFESSOR_AFFECTION:
        return state.affection >= constants.AFFECTION_MAX
    return state.stats[stat] >= constants.STAT_MAX


def calc_success_rate(state: GameState, choice: Choice) -> Decimal:
    """以選項的成功與失敗結果判定滿分加成，每項能力只算一次。"""
    if choice.success is None or choice.failure is None:
        raise ValueError("只有具備成功與失敗結果的大事件選項可計算成功率")

    affected = set()
    for outcome in (choice.success, choice.failure):
        affected.update(stat for stat, delta in outcome.stat_changes.items() if delta != 0)
        affected.update(outcome.set_stats_to_max)
    affected.intersection_update(constants.STAT_NAMES)
    maxed_count = sum(is_maxed(state, stat) for stat in affected)
    rate = Decimal(state.student.base_major_event_success_rate)
    rate += constants.MAX_STAT_SUCCESS_RATE_BONUS * maxed_count
    return min(rate, constants.MAX_MAJOR_EVENT_SUCCESS_RATE)
