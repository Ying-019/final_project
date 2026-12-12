"""依玩家選項結算大事件與隨機事件。"""

from decimal import Decimal
from random import Random
from typing import Literal, TypedDict

from .dice import roll_success
from .models import Choice, MainEvent, Number, Outcome, RandomEvent
from .rules import apply_stat_changes, calc_success_rate
from .state import GameState


class EventResult(TypedDict):
    text: str
    stat_changes: dict[str, Number]


class MainEventResult(EventResult):
    success: bool
    success_rate: Decimal


def _get_choice(event: MainEvent | RandomEvent, choice_id: int) -> Choice:
    for choice in event.choices:
        if type(choice_id) is int and choice.id == choice_id:
            return choice
    raise ValueError(f"事件 {event.id} 沒有選項 {choice_id}")


def _apply_outcome(state: GameState, outcome: Outcome) -> dict[str, Number]:
    changes: dict[str, Number | Literal["MAX"]] = dict(outcome.stat_changes)
    for stat in outcome.set_stats_to_max:
        changes[stat] = "MAX"
    actual_changes = apply_stat_changes(state, changes)
    state.flags.update(outcome.set_flags)
    return actual_changes


def resolve_main_event(
    state: GameState, event: MainEvent, choice_id: int, rng: Random
) -> MainEventResult:
    """判定成功或失敗，套用該結果並回傳實際變動。"""
    choice = _get_choice(event, choice_id)
    rate = calc_success_rate(state, choice)
    success = roll_success(rate, rng)
    outcome = choice.success if success else choice.failure
    if outcome is None:
        raise ValueError(f"事件 {event.id} 的選項 {choice_id} 缺少結果")
    return {
        "success": success,
        "success_rate": rate,
        "text": outcome.text or choice.text,
        "stat_changes": _apply_outcome(state, outcome),
    }


def resolve_random_event(state: GameState, event: RandomEvent, choice_id: int) -> EventResult:
    """直接套用所選選項的固定結果。"""
    choice = _get_choice(event, choice_id)
    if choice.outcome is None:
        raise ValueError(f"事件 {event.id} 的選項 {choice_id} 缺少固定結果")
    return {
        "text": choice.outcome.text or choice.text,
        "stat_changes": _apply_outcome(state, choice.outcome),
    }
