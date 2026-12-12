"""記錄一局遊戲的進度與玩家狀態。"""

from dataclasses import dataclass, field

from .constants import AFFECTION_INITIAL
from .models import Number, Student


@dataclass
class GameState:
    student: Student
    stats: dict[str, Number]
    affection: Number = AFFECTION_INITIAL
    flags: dict[str, bool] = field(default_factory=lambda: {"broke_curse": False})
    used_random_events: set[str] = field(default_factory=set)
    phase: str = "initial_allocation"
    history: list[dict[str, str]] = field(default_factory=list)


def new_game(student: Student) -> GameState:
    """選定角色後，建立一局處於開學配點階段的遊戲。"""
    return GameState(
        student=student,
        stats=student.base_stats.copy(),
        history=[
            {
                "phase": "character_selection",
                "student_id": student.id,
                "text": f"選擇角色：{student.name}",
            },
        ],
    )
