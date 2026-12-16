"""透過終端機試玩文字冒險遊戲。"""

import argparse

from game.constants import PROFESSOR_AFFECTION, STAT_NAMES
from game.data_loader import DataLoadError
from game.engine import Game


def read_choice(step):
    if "points" in step:
        if step["rolled_points"] is not None:
            print(f"期中骰擲出 {step['rolled_points']} 點。")
        if step["points"] == 0:
            return {}
        print("請按選項順序輸入四個整數，以空格分隔。")
        values = input("配點 > ").split()
        if len(values) != len(step["options"]):
            raise ValueError("請輸入四個點數，未分配的項目請填 0")
        try:
            return {option["id"]: int(value) for option, value in zip(step["options"], values)}
        except ValueError as error:
            raise ValueError("點數必須是整數") from error

    value = input("選擇 > ").strip()
    if step["phase"] == "character_selection":
        return value.upper()
    try:
        return int(value)
    except ValueError as error:
        raise ValueError("請輸入選項編號") from error


def print_debug(result):
    rate = result.get("success_rate")
    print(f"[除錯] 成功率：{rate.normalize():%}" if rate is not None else "[除錯] 成功率：不適用")
    names = {**STAT_NAMES, PROFESSOR_AFFECTION: "教授好感度"}
    changes = result.get("stat_changes", {})
    text = "、".join(f"{names[stat]} {delta:+}" for stat, delta in changes.items() if delta)
    print(f"[除錯] 實際變化：{text or '無'}")


def format_stats(stats):
    parts = []
    for stat, label in STAT_NAMES.items():
        value = stats[stat]
        whole = int(value)
        parts.append(f"{label} {whole if value == whole else value}")
    return "、".join(parts)


def play(seed=None, debug=False):
    game = Game()
    game.start(seed)
    while not game.is_finished():
        step = game.get_current_step()
        print(f"\n【{step['phase_name']}】\n{step['prompt']}")
        if "stats" in step:
            print(f"目前能力：{format_stats(step['stats'])}")
        for option in step["options"]:
            if "max_points" in option:
                print(f"  {option['text']}（最多 {option['max_points']} 點）")
            elif "college" in option:
                print(f"  {option['id']}. {option['text']}（{option['college']}）")
                print(f"     {option['description']}")
                print(f"     基礎能力：{format_stats(option['base_stats'])}")
            else:
                print(f"  {option['id']}. {option['text']}")

        try:
            result = game.submit(read_choice(step))
        except ValueError as error:
            print(f"輸入有誤：{error}")
            continue
        if "success" in result:
            print("成功！" if result["success"] else "失敗。")
        print(result["text"])
        if debug:
            print_debug(result)

    ending = game.get_ending()
    print(f"\n【結局】\n學期成績：{ending['score']:.2f}（{ending['academic_label']}）")
    print(f"評語：{ending['comment']}")
    print(f"標籤：{'、'.join(ending['labels'])}")
    print(f"最終能力：{format_stats(ending['stats'])}")


def main():
    parser = argparse.ArgumentParser(description="霸道教授愛上我｜終端機試玩")
    parser.add_argument("--debug", action="store_true", help="顯示成功率與實際數值變化")
    parser.add_argument("--seed", type=int, help="固定亂數種子")
    args = parser.parse_args()
    try:
        play(seed=args.seed, debug=args.debug)
    except DataLoadError as error:
        parser.exit(1, f"載入遊戲失敗：{error}\n")
    except (EOFError, KeyboardInterrupt):
        print("\n已離開遊戲。")


if __name__ == "__main__":
    main()
