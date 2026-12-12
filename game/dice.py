"""集中處理遊戲中的隨機抽取，由呼叫端傳入獨立的 Random 實例。"""

from collections.abc import Mapping, Sequence
from decimal import Decimal
from itertools import permutations
from random import Random

from .constants import MAX_MAJOR_EVENT_SUCCESS_RATE, MIDTERM_DIE_FACES
from .models import Number, RandomEvent

RANDOM_EVENT_POSITIONS = {"d": 1, "h": 3}


def roll_success(rate: Number | float, rng: Random) -> bool:
    """依 0～1 的成功率抽取一次。"""
    probability = Decimal(str(rate))
    if not probability.is_finite() or not 0 <= probability <= MAX_MAJOR_EVENT_SUCCESS_RATE:
        raise ValueError("成功率必須介於 0 和 1 之間")
    return Decimal(str(rng.random())) < probability


def roll_die(weights: Mapping[str, int] | Sequence[int], rng: Random) -> int:
    """依骰面 1～6 的正整數權重擲骰。"""
    if isinstance(weights, Mapping):
        face_keys = tuple(str(face) for face in MIDTERM_DIE_FACES)
        if weights.keys() != set(face_keys):
            raise ValueError("骰子必須設定骰面 1～6 的權重")
        ordered_weights = [weights[face] for face in face_keys]
    else:
        ordered_weights = list(weights)
    if len(ordered_weights) != len(MIDTERM_DIE_FACES) or any(
        type(weight) is not int or weight <= 0 for weight in ordered_weights
    ):
        raise ValueError("骰子必須有六個正整數權重")
    return rng.choices(MIDTERM_DIE_FACES, weights=ordered_weights, k=1)[0]


def draw_random_events(
    events: Sequence[RandomEvent], n: int = 3, *, rng: Random
) -> list[RandomEvent]:
    """等機率抽取一組符合位置限制且不重複的有序事件。"""
    if type(n) is not int or not 0 <= n <= len(events):
        raise ValueError("抽取數量必須介於 0 和事件總數之間")
    if len({event.id for event in events}) != len(events):
        raise ValueError("候選事件的 ID 不得重複")

    valid_orders = [
        order for order in permutations(events, n)
        if all(
            RANDOM_EVENT_POSITIONS.get(event.id, position) == position
            for position, event in enumerate(order, start=1)
        )
    ]
    if not valid_orders:
        raise ValueError("沒有符合位置限制的事件排列")
    return list(rng.choice(valid_orders))
