"""遊戲資料模型。from_dict 接收已驗證的 JSON 資料。"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Union

Number = Union[int, Decimal]


@dataclass
class Student:
    id: str
    name: str
    college: str
    description: str
    base_stats: dict[str, Number]
    event_multipliers: dict[str, Number]
    base_major_event_success_rate: Number
    midterm_die_weights: dict[str, int]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Student:
        return cls(
            id=data["id"],
            name=data["name"],
            college=data["college"],
            description=data["description"],
            base_stats=dict(data["base_stats"]),
            event_multipliers=dict(data["event_multipliers"]),
            base_major_event_success_rate=data["base_major_event_success_rate"],
            midterm_die_weights=dict(data["midterm_die_weights"]),
        )


@dataclass
class Professor:
    id: str
    name: str
    description: str
    credits: int
    ease: int
    sweetness: int
    base_exam_score: int
    exam_score_multiplier: Number
    initial_affection: int
    max_affection: int
    affection_multiplier: Number

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Professor:
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            credits=data["credits"],
            ease=data["ease"],
            sweetness=data["sweetness"],
            base_exam_score=data["base_exam_score"],
            exam_score_multiplier=data["exam_score_multiplier"],
            initial_affection=data["initial_affection"],
            max_affection=data["max_affection"],
            affection_multiplier=data["affection_multiplier"],
        )


@dataclass
class Outcome:
    text: str | None
    stat_changes: dict[str, Number]
    set_stats_to_max: list[str]
    set_flags: dict[str, bool]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Outcome:
        return cls(
            text=data.get("text"),
            stat_changes=dict(data.get("stat_changes", {})),
            set_stats_to_max=list(data.get("set_stats_to_max", [])),
            set_flags=dict(data.get("set_flags", {})),
        )


@dataclass
class Choice:
    id: int
    text: str
    success: Outcome | None = None
    failure: Outcome | None = None
    outcome: Outcome | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Choice:
        results = {
            key: Outcome.from_dict(data[key])
            for key in ("success", "failure", "outcome")
            if key in data
        }
        return cls(id=data["id"], text=data["text"], **results)


@dataclass
class MainEvent:
    id: int
    prompt: str
    choices: list[Choice]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MainEvent:
        return cls(
            id=data["id"],
            prompt=data["prompt"],
            choices=[Choice.from_dict(choice) for choice in data["choices"]],
        )


@dataclass
class RandomEvent:
    id: str
    prompt: str
    choices: list[Choice]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RandomEvent:
        return cls(
            id=data["id"],
            prompt=data["prompt"],
            choices=[Choice.from_dict(choice) for choice in data["choices"]],
        )


@dataclass
class RandomEventSettings:
    draw_count: int
    allow_repeats: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RandomEventSettings:
        return cls(draw_count=data["draw_count"], allow_repeats=data["allow_repeats"])


@dataclass
class EndingData:
    academic_tiers: dict[str, dict[str, Number | str]]
    stat_tiers: dict[str, dict[str, dict[str, Number]]]
    labels: dict[str, dict[str, int | str]]
    comments: dict[str, dict[str, dict[str, str]]]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EndingData:
        return cls(
            academic_tiers=data["academic_tiers"],
            stat_tiers=data["stat_tiers"],
            labels=data["labels"],
            comments=data["comments"],
        )
