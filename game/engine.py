"""提供介面組啟動遊戲、查詢階段與送出選擇的入口。"""

from collections.abc import Mapping
from math import floor
from random import Random
from typing import Any

from .allocation import apply_allocation, midterm_points
from .constants import ALLOCATION_LABELS, INITIAL_ALLOCATION_POINTS, STAGE_NAMES, STAGE_ORDER, STAT_MAX
from .data_loader import load_game_data
from .dice import draw_random_events
from .ending import EndingResult, build_ending
from .events import resolve_main_event, resolve_random_event
from .models import MainEvent, RandomEvent
from .scoring import exam_score
from .state import GameState, new_game


class GameError(ValueError):
    """目前的遊戲階段無法接受這項操作。"""


class Game:
    """使用 start()、get_current_step() 與 submit() 完成一局遊戲。"""

    def __init__(self) -> None:
        self._phase: str | None = None
        self._state: GameState | None = None

    def start(self, seed=None) -> None:
        """載入資料並開新局。相同 seed 和選擇會重現相同結果。"""
        data = load_game_data()
        rng = Random(seed)
        random_events = draw_random_events(
            data["random_events"], data["random_event_settings"].draw_count, rng=rng
        )
        self._students = {student.id: student for student in data["students"]}
        self._main_events = {event.id: event for event in data["main_events"]}
        self._random_events = random_events
        self._professors = data["professors"]
        self._ending_data = data["ending"]
        self._rng = rng
        self._state = None
        self._midterm_roll = None
        self._phase = STAGE_ORDER[0]

    def _current_phase(self) -> str:
        if self._phase is None:
            raise GameError("請先呼叫 start() 開始遊戲")
        return self._phase

    def _selected_state(self) -> GameState:
        if self._state is None:
            raise GameError("請先選擇角色")
        return self._state

    def _event(self, phase: str) -> MainEvent | RandomEvent:
        event_type, position = phase.rsplit("_", 1)
        if event_type == "main_event":
            return self._main_events[int(position)]
        return self._random_events[int(position) - 1]

    def _allocation_total(self, phase: str) -> int:
        if phase == "initial_allocation":
            return INITIAL_ALLOCATION_POINTS
        if self._midterm_roll is None:
            raise GameError("尚未擲出期中配點點數")
        return self._midterm_roll

    def get_current_step(self) -> dict[str, Any]:
        """回傳階段鍵、顯示名稱、題目、選項與該階段所需的資料。"""
        phase = self._current_phase()
        step: dict[str, Any] = {"phase": phase, "phase_name": STAGE_NAMES[phase]}
        if self._state is not None:
            step["stats"] = self._state.stats.copy()
            step["affection"] = self._state.affection
            step["student"] = {
                "name": self._state.student.name,
                "college": self._state.student.college,
            }
        if phase == "character_selection":
            return {
                **step,
                "prompt": "請選擇角色",
                "options": [
                    {"id": student.id, "text": student.name, "college": student.college,
                     "description": student.description, "base_stats": student.base_stats.copy(),
                     "event_multipliers": student.event_multipliers.copy(),
                     "base_success_rate": student.base_major_event_success_rate,
                     "die_weights": student.midterm_die_weights.copy()}
                    for student in self._students.values()
                ],
            }
        if phase == "summary":
            state = self._selected_state()
            return {
                **step, "prompt": "遊戲結局", "options": [], "ending": self.get_ending(),
                "exam_results": [
                    {"name": professor.name, "description": professor.description, "ease": professor.ease,
                     "sweetness": professor.sweetness, "score": exam_score(state, professor)}
                    for professor in self._professors
                ],
            }
        if phase in ("initial_allocation", "midterm_allocation"):
            state = self._selected_state()
            total = self._allocation_total(phase)
            options = [
                {"id": stat, "text": label,
                 "max_points": max(0, floor(STAT_MAX - state.stats[stat]))}
                for stat, label in ALLOCATION_LABELS.items()
            ]
            points = min(total, sum(option["max_points"] for option in options))
            return {
                **step,
                "prompt": f"請分配 {points} 點",
                "options": options,
                "points": points,
                "rolled_points": self._midterm_roll,
            }
        event = self._event(phase)
        return {
            **step,
            "event_id": event.id,
            "prompt": event.prompt,
            "options": [{"id": choice.id, "text": choice.text} for choice in event.choices],
        }

    def submit(self, choice: str | int | Mapping[str, int]) -> dict[str, Any]:
        """接受角色 ID、事件選項 ID 或配點字典，並回傳當步結果。"""
        phase = self._current_phase()
        if phase == "summary":
            raise GameError("本局已結束，可呼叫 get_ending() 查看結局")

        details = {}
        if phase == "character_selection":
            if not isinstance(choice, str) or choice not in self._students:
                raise GameError("請輸入選項中的角色 ID")
            self._state = new_game(self._students[choice])
            result = {"text": self._state.history[0]["text"], "student_id": choice}
        else:
            state = self._selected_state()
            try:
                if phase in ("initial_allocation", "midterm_allocation"):
                    if not isinstance(choice, Mapping):
                        raise GameError("請用字典指定每項能力的配點")
                    changes = apply_allocation(state, choice, total=self._allocation_total(phase))
                    result = {"text": "配點完成", "stat_changes": changes}
                else:
                    if type(choice) is not int:
                        raise GameError("請輸入整數的事件選項 ID")
                    event = self._event(phase)
                    if isinstance(event, MainEvent):
                        result = resolve_main_event(state, event, choice, self._rng)
                    else:
                        result = resolve_random_event(state, event, choice)
                        state.used_random_events.add(event.id)
                    details = {"event_id": str(event.id), "choice_id": str(choice)}
            except ValueError as error:
                raise GameError(f"{STAGE_NAMES[phase]}：{error}") from error
            state.history.append({"phase": phase, "text": result["text"], **details})

        next_phase = STAGE_ORDER[STAGE_ORDER.index(phase) + 1]
        state = self._selected_state()
        if next_phase == "midterm_allocation":
            self._midterm_roll = midterm_points(state, self._rng)
        self._phase = state.phase = next_phase
        return {**result, "phase": phase, "next_phase": next_phase}

    def is_finished(self) -> bool:
        """判斷是否已進入結局。"""
        return self._phase == "summary"

    def get_ending(self) -> EndingResult:
        """回傳本局結局。"""
        if not self.is_finished():
            raise GameError("遊戲尚未結束")
        return build_ending(
            self._selected_state(), ending=self._ending_data, professors=self._professors
        )
