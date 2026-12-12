"""載入並驗證遊戲所需的四份 JSON。"""

import json
from decimal import Decimal, DecimalException
from pathlib import Path

from . import constants as rules
from .models import EndingData, MainEvent, Professor, RandomEvent, RandomEventSettings, Student

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STAT_KEYS = set(rules.STAT_NAMES)
EFFECT_KEYS = STAT_KEYS | {rules.PROFESSOR_AFFECTION}


class DataLoadError(ValueError):
    """遊戲資料無法讀取或不符合格式。"""


def _require(condition, path, message):
    if not condition:
        raise DataLoadError(f"{path}：{message}")


def _object(value, path, required=()):
    _require(isinstance(value, dict), path, "必須是 JSON 物件")
    for key in required:
        _require(key in value, f"{path}.{key}", "缺少必要欄位")
    return value


def _text(value, path):
    _require(isinstance(value, str) and value.strip(), path, "必須是非空文字")


def _number(value, path, low=None, high=None, *, integer=False):
    valid = type(value) is int or (
        not integer and isinstance(value, Decimal) and value.is_finite()
    )
    _require(valid, path, "必須是整數" if integer else "必須是有限數值")
    if low is not None:
        _require(value >= low, path, f"不得小於 {low}")
    if high is not None:
        _require(value <= high, path, f"不得大於 {high}")


def _records(value, path, ids):
    _require(isinstance(value, list) and len(value) == len(ids), path,
             f"必須是含有 {len(ids)} 筆資料的陣列")
    seen = set()
    id_type = type(ids[0])
    for index, record in enumerate(value):
        location = f"{path}[{index}]"
        _object(record, location, ("id",))
        record_id = record["id"]
        _require(type(record_id) is id_type and record_id in ids, f"{location}.id",
                 f"必須是 {list(ids)} 之一")
        _require(record_id not in seen, f"{location}.id", f"重複的 ID {record_id}")
        seen.add(record_id)
        yield record, location


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"重複的 JSON 欄位 {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"JSON 不接受 {value}")


def _read(directory, filename, required):
    path = directory / filename
    try:
        with path.open(encoding="utf-8") as source:
            data = json.load(source, parse_float=Decimal,
                             object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    except json.JSONDecodeError as error:
        raise DataLoadError(
            f"{path}：JSON 格式錯誤（第 {error.lineno} 行、第 {error.colno} 欄）"
            f"：{error.msg}"
        ) from error
    except (OSError, ValueError, DecimalException, RecursionError) as error:
        raise DataLoadError(f"{path}：無法載入資料（{error}）") from error
    return _object(data, filename, required)


def _validate_characters(data):
    student_fields = ("name", "college", "description", "event_multipliers",
                      "base_stats", "base_major_event_success_rate", "midterm_die_weights")
    faces = {str(face) for face in rules.MIDTERM_DIE_FACES}
    for student, path in _records(data["students"], "characters.json.students", "ABCDEF"):
        _object(student, path, student_fields)
        for field in ("name", "college", "description"):
            _text(student[field], f"{path}.{field}")
        stats = _object(student["base_stats"], f"{path}.base_stats")
        _require(stats.keys() == STAT_KEYS, f"{path}.base_stats", "必須包含且僅包含四項能力")
        for key, value in stats.items():
            _number(value, f"{path}.base_stats.{key}", rules.STAT_MIN, rules.STAT_MAX)
        multipliers = _object(student["event_multipliers"], f"{path}.event_multipliers")
        for key, value in multipliers.items():
            location = f"{path}.event_multipliers.{key}"
            _require(key in EFFECT_KEYS, location, "未知的倍率欄位")
            _number(value, location, 0)
            _require(value > 0, location, "倍率必須大於 0")
        _number(student["base_major_event_success_rate"],
                f"{path}.base_major_event_success_rate", 0, rules.MAX_MAJOR_EVENT_SUCCESS_RATE)
        weights = _object(student["midterm_die_weights"], f"{path}.midterm_die_weights")
        _require(weights.keys() == faces, f"{path}.midterm_die_weights", "必須設定且僅設定骰面 1～6")
        for face, weight in weights.items():
            _number(weight, f"{path}.midterm_die_weights.{face}", 1, integer=True)

    professor_numbers = {
        "credits": (3, 3),
        "ease": (1, 5),
        "sweetness": (1, 5),
        "base_exam_score": (rules.BASE_EXAM_SCORE, rules.BASE_EXAM_SCORE),
        "initial_affection": (rules.AFFECTION_INITIAL, rules.AFFECTION_INITIAL),
        "max_affection": (rules.AFFECTION_MAX, rules.AFFECTION_MAX),
    }
    for professor, path in _records(data["professors"], "characters.json.professors", "甲乙丙丁戊"):
        _object(professor, path, ("name", "description", *professor_numbers,
                                  "exam_score_multiplier", "affection_multiplier"))
        for field in ("name", "description"):
            _text(professor[field], f"{path}.{field}")
        for field, (low, high) in professor_numbers.items():
            _number(professor[field], f"{path}.{field}", low, high, integer=True)
        for field in ("exam_score_multiplier", "affection_multiplier"):
            location = f"{path}.{field}"
            _number(professor[field], location, 0)
            _require(professor[field] > 0, location, "倍率必須大於 0")


def _validate_outcome(outcome, path, *, main, romance_flag):
    _object(outcome, path, ("text",) if main else ("stat_changes",))
    if "text" in outcome:
        _text(outcome["text"], f"{path}.text")
    _require(any(key in outcome for key in ("stat_changes", "set_stats_to_max", "set_flags")),
             path, "缺少結果效果")
    changes = _object(outcome.get("stat_changes", {}), f"{path}.stat_changes")
    for key, delta in changes.items():
        location = f"{path}.stat_changes.{key}"
        _require(key in EFFECT_KEYS, location, "未知的能力或好感度欄位")
        _number(delta, location)
    if "set_stats_to_max" in outcome:
        stats = outcome["set_stats_to_max"]
        location = f"{path}.set_stats_to_max"
        _require(isinstance(stats, list) and stats, location, "必須是非空陣列")
        _require(all(isinstance(stat, str) and stat in STAT_KEYS for stat in stats),
                 location, "只能設定四項能力")
        _require(len(set(stats)) == len(stats), location, "能力不得重複")
    if "set_flags" in outcome:
        flags = _object(outcome["set_flags"], f"{path}.set_flags")
        for key, value in flags.items():
            _require(key == romance_flag and type(value) is bool, f"{path}.set_flags.{key}",
                     f"必須是布林值的 {romance_flag}")


def _validate_events(events, path, event_ids, choice_ids, outcomes, romance_flag):
    for event, location in _records(events, path, event_ids):
        _object(event, location, ("prompt", "choices"))
        _text(event["prompt"], f"{location}.prompt")
        for choice, choice_path in _records(event["choices"], f"{location}.choices", choice_ids):
            _object(choice, choice_path, ("text", *outcomes))
            _text(choice["text"], f"{choice_path}.text")
            for field in {"success", "failure", "outcome"}.difference(outcomes):
                _require(field not in choice, f"{choice_path}.{field}", "此事件類型不適用的結果")
            for field in outcomes:
                _validate_outcome(choice[field], f"{choice_path}.{field}",
                                  main=field != "outcome", romance_flag=romance_flag)


def _validate_tiers(tiers, path, tier_ids, expected_cuts=None):
    _object(tiers, path, tier_ids)
    _require(tiers.keys() == set(tier_ids), path, "包含未知的分級")
    previous = None
    for index, key in enumerate(tier_ids):
        location = f"{path}.{key}"
        tier = _object(tiers[key], location)
        if index:
            _number(tier.get("min_inclusive"), f"{location}.min_inclusive")
            _require(tier["min_inclusive"] == previous, location, "分級門檻必須連續且不重疊")
        else:
            _require("min_inclusive" not in tier, location, "最低級別不得設定下限")
        if index == len(tier_ids) - 1:
            _require("max_exclusive" not in tier, location, "最高級別不得設定上限")
            continue
        upper = tier.get("max_exclusive")
        _number(upper, f"{location}.max_exclusive")
        _require(previous is None or previous < upper, location, "分級門檻必須遞增")
        if expected_cuts is not None:
            _require(upper == expected_cuts[index], location, "分級門檻與遊戲常數不一致")
        else:
            _require(rules.STAT_MIN < upper <= rules.STAT_MAX, location, "分級門檻超出能力範圍")
        previous = upper


def _validate_ending(data):
    academic = ("retake", "pass", "honors")
    levels = ("low", "medium", "high")
    _validate_tiers(data["academic_tiers"], "ending.json.academic_tiers", academic,
                    (rules.PASS_SCORE, rules.HONORS_SCORE))
    for key in academic:
        tier = data["academic_tiers"][key]
        _text(tier.get("label"), f"ending.json.academic_tiers.{key}.label")
        if "text" in tier or key == "honors":
            _text(tier.get("text"), f"ending.json.academic_tiers.{key}.text")

    stat_tiers = _object(data["stat_tiers"], "ending.json.stat_tiers",
                         (rules.SOCIAL, rules.FITNESS))
    for stat in (rules.SOCIAL, rules.FITNESS):
        _validate_tiers(stat_tiers[stat], f"ending.json.stat_tiers.{stat}", levels)

    labels = _object(data["labels"], "ending.json.labels", (rules.SOCIAL, rules.ROMANCE))
    social = _object(labels[rules.SOCIAL], "ending.json.labels.social", ("value", "label"))
    _number(social["value"], "ending.json.labels.social.value",
            rules.STAT_MAX, rules.STAT_MAX, integer=True)
    _text(social["label"], "ending.json.labels.social.label")
    romance = _object(labels[rules.ROMANCE], "ending.json.labels.romance",
                      ("flag", "when_true", "when_false"))
    for key in ("flag", "when_true", "when_false"):
        _text(romance[key], f"ending.json.labels.romance.{key}")

    comments = _object(data["comments"], "ending.json.comments", academic)
    for grade in academic:
        social_levels = _object(comments[grade], f"ending.json.comments.{grade}", levels)
        for social_level in levels:
            path = f"ending.json.comments.{grade}.{social_level}"
            fitness_levels = _object(social_levels[social_level], path, levels)
            for fitness_level in levels:
                _text(fitness_levels[fitness_level], f"{path}.{fitness_level}")
    return romance["flag"]


def load_game_data(data_dir=DATA_DIR):
    """回傳包含各類遊戲資料物件的字典。

    小數以 Decimal 保留。檔案或欄位有錯時拋出 DataLoadError。
    """
    directory = Path(data_dir)
    characters = _read(directory, "characters.json", ("students", "professors"))
    main = _read(directory, "main_events.json", ("main_events",))
    random = _read(directory, "random_events.json", ("random_events", "draw_count", "allow_repeats"))
    ending = _read(directory, "ending.json", ("academic_tiers", "stat_tiers", "labels", "comments"))

    _validate_characters(characters)
    romance_flag = _validate_ending(ending)
    _validate_events(main["main_events"], "main_events.json.main_events",
                     (1, 2, 3), (1, 2, 3, 4), ("success", "failure"), romance_flag)
    _validate_events(random["random_events"], "random_events.json.random_events",
                     "abcdefgh", (1, 2), ("outcome",), romance_flag)
    draw_count = sum(stage.startswith("random_event_") for stage in rules.STAGE_ORDER)
    _number(random["draw_count"], "random_events.json.draw_count",
            draw_count, draw_count, integer=True)
    _require(random["allow_repeats"] is False, "random_events.json.allow_repeats",
             "必須為 false，隨機事件不得重複")

    return {
        "students": [Student.from_dict(student) for student in characters["students"]],
        "professors": [Professor.from_dict(professor) for professor in characters["professors"]],
        "main_events": [MainEvent.from_dict(event) for event in main["main_events"]],
        "random_events": [RandomEvent.from_dict(event) for event in random["random_events"]],
        "random_event_settings": RandomEventSettings.from_dict(random),
        "ending": EndingData.from_dict(ending),
    }
