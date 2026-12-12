"""驗證並套用開學與期中的能力配點。"""

from collections.abc import Mapping
from math import floor
from random import Random

from .constants import ALLOCATION_LABELS, STAT_MAX, STAT_NAMES
from .dice import roll_die
from .models import Number
from .rules import apply_stat_changes
from .state import GameState

STAT_BY_ALLOCATION_LABEL = {label: stat for stat, label in ALLOCATION_LABELS.items()}


def _validate(
    alloc: Mapping[str, int], total: int | None, state: GameState | None
) -> dict[str, int]:
    points_by_stat = {}
    for name, points in alloc.items():
        stat = STAT_BY_ALLOCATION_LABEL.get(name, name)
        if stat not in STAT_NAMES:
            raise ValueError(f"未知的配點選項：{name}")
        if stat in points_by_stat:
            raise ValueError(f"重複分配能力：{STAT_NAMES[stat]}")
        if type(points) is not int or points < 0:
            raise ValueError(f"{name}的分配點數必須是非負整數")
        points_by_stat[stat] = points

    if state is not None:
        capacity = {stat: max(0, floor(STAT_MAX - state.stats[stat])) for stat in STAT_NAMES}
        for stat, points in points_by_stat.items():
            if points > capacity[stat]:
                raise ValueError(f"{STAT_NAMES[stat]}最多還能分配 {capacity[stat]} 點")

    if total is not None:
        if type(total) is not int or total < 0:
            raise ValueError("可分配的總點數必須是非負整數")
        required = min(total, sum(capacity.values())) if state is not None else total
        if sum(points_by_stat.values()) != required:
            raise ValueError(f"分配點數總和必須等於 {required} 點")
    return points_by_stat


def validate_allocation(
    alloc: Mapping[str, int], total: int, *, state: GameState | None = None
) -> None:
    """驗證點數總和，傳入 state 時一併檢查各項能力的剩餘空間。"""
    if type(total) is not int or total < 0:
        raise ValueError("可分配的總點數必須是非負整數")
    _validate(alloc, total, state)


def apply_allocation(
    state: GameState, alloc: Mapping[str, int], *, total: int | None = None
) -> dict[str, Number]:
    """驗證上限並套用配點，傳入 total 時也驗證本次點數總和。"""
    changes = _validate(alloc, total, state)
    return apply_stat_changes(state, changes, use_multiplier=False)


def midterm_points(state: GameState, rng: Random) -> int:
    """使用所選角色的骰面權重，決定期中可分配的點數。"""
    return roll_die(state.student.midterm_die_weights, rng)
