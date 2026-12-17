import tkinter as tk
from tkinter import messagebox
from decimal import Decimal
from pathlib import Path

if not __package__:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from game.constants import (
    AFFECTION_MAX, FITNESS, INTELLIGENCE, PROFESSOR_AFFECTION, ROMANCE, SOCIAL,
    STAT_MAX, STAT_NAMES,
)
from game.data_loader import DataLoadError
from game.ending import stat_tier
from game.engine import Game, GameError


ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"
ALLOCATION_ICONS = {
    INTELLIGENCE: "icon_intel.png",
    ROMANCE: "icon_romance.png",
    SOCIAL: "icon_social.png",
    FITNESS: "icon_fitness.png",
}

STAT_LABELS = {**STAT_NAMES, PROFESSOR_AFFECTION: "教授好感度"}


def format_value(value):
    return str(int(value)) if value == int(value) else str(value)

class BossyProfessorGameUI:
    def __init__(self, root):
        self.root = root
        self.root.title("霸道教授愛上我 - 政大生存模擬器")
        self.root.geometry("1080x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#F5F3EF")

        # 設定全局字型
        self.font_title = ("Microsoft JhengHei", 22, "bold")
        self.font_subtitle = ("Microsoft JhengHei", 14, "bold")
        self.font_body = ("Microsoft JhengHei", 12)
        self.font_small = ("Microsoft JhengHei", 10)
        self.font_btn = ("Microsoft JhengHei", 11, "bold")

        self.game = Game()
        self.show_start = True
        self._images = {}
        self.student_id = None

        # 建立頂部狀態列 (初始隱藏，進遊戲後顯示)
        self.top_bar = tk.Frame(self.root, bg="#2C3E50", height=60)
        self.setup_top_bar()

        # 主畫面容器 (所有頁面都在這裡切換)
        self.main_container = tk.Frame(self.root, bg="#F5F3EF")
        self.main_container.pack(fill="both", expand=True)

        # 啟動第一個畫面
        self.render_current_stage()

    # ==========================================
    # 1. 頂部狀態列 (HUD：顯示角色、四維屬性、好感度)
    # ==========================================
    def setup_top_bar(self):
        self.lbl_char_info = tk.Label(
            self.top_bar, text="",
            fg="white", bg="#2C3E50", font=self.font_subtitle
        )
        self.lbl_char_info.pack(side="left", padx=20, pady=12)

        self.lbl_stats = tk.Label(
            self.top_bar, 
            text="",
            fg="#F1C40F", bg="#2C3E50", font=self.font_body
        )
        self.lbl_stats.pack(side="right", padx=(20, 8), pady=12)

    def update_top_bar(self, step):
        student = step["student"]
        self.lbl_char_info.config(text=f"{student['name']}（{student['college']}）")
        stats = [
            f"{label}: {format_value(step['stats'][stat])}/{STAT_MAX}"
            for stat, label in STAT_NAMES.items()
        ]
        stats.append(f"教授好感: {format_value(step['affection'])}/{AFFECTION_MAX}")
        self.lbl_stats.config(text="  |  ".join(stats))

    def load_image(self, *parts):
        path = ASSET_DIR.joinpath(*parts)
        if path not in self._images:
            self._images[path] = tk.PhotoImage(master=self.root, file=str(path))
        return self._images[path]

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def start_game(self):
        try:
            self.game.start()
        except (DataLoadError, ValueError) as error:
            messagebox.showerror("無法開始遊戲", str(error))
            return
        self.student_id = None
        self.show_start = False
        self.render_current_stage()

    def submit_choice(self, choice):
        try:
            return self.game.submit(choice)
        except GameError as error:
            messagebox.showwarning("無法送出選擇", str(error))
            return None

    def render_current_stage(self):
        self.clear_container()
        if self.show_start:
            self.top_bar.pack_forget()
            self.build_start_screen()
            return

        step = self.game.get_current_step()
        phase = step["phase"]
        if phase == "character_selection":
            self.top_bar.pack_forget()
            self.build_select_char_screen(step)
            return

        self.top_bar.pack(side="top", fill="x", before=self.main_container)
        self.update_top_bar(step)
        if phase == "initial_allocation":
            self.build_allocation_screen(step)
        elif phase == "midterm_allocation":
            self.build_midterm_dice_screen()
        elif phase == "summary":
            self.build_summary_screen(step)
        else:
            self.build_event_screen(
                stage_tag=f"【{step['phase_name']}】",
                title=step["phase_name"],
                desc=step["prompt"],
                options=step["options"],
                is_major=phase.startswith("main_event_"),
                event_id=step["event_id"],
            )

    # ==========================================
    # 畫面 A：開始畫面
    # ==========================================
    def build_start_screen(self):
        frame = tk.Frame(self.main_container, bg="#F5F3EF")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        cover = self.load_image("cover.png")
        tk.Label(frame, image=cover, bg="#F5F3EF", borderwidth=0).pack(pady=15)

        tk.Label(frame, text="霸道教授愛上我", font=("Microsoft JhengHei", 28, "bold"), bg="#F5F3EF", fg="#2C3E50").pack(pady=5)
        tk.Label(frame, text="政大一學期生存與戀愛模擬器", font=self.font_subtitle, bg="#F5F3EF", fg="#7F8C8D").pack(pady=5)

        btn_start = tk.Button(
            frame, text="開始新學期 ▶", font=("Microsoft JhengHei", 14, "bold"),
            bg="#E74C3C", fg="black", width=20, height=2, cursor="hand2",
            command=self.start_game
        )
        btn_start.pack(pady=25)

    # ==========================================
    # 畫面 B：選擇角色 (6位角色卡片排版)
    # ==========================================
    def build_select_char_screen(self, step):
        tk.Label(
            self.main_container, text="第一步：選擇你的政大學生角色",
            font=self.font_title, bg="#F5F3EF", fg="#2C3E50"
        ).pack(pady=15)

        grid_frame = tk.Frame(self.main_container, bg="#F5F3EF")
        grid_frame.pack(padx=30, pady=5, fill="both", expand=True)
        for column in range(2):
            grid_frame.grid_columnconfigure(column, weight=1, uniform="character_cards")

        for idx, option in enumerate(step["options"]):
            name, col, desc = option["text"], option["college"], option["description"]
            stats = " ".join(f"{label}{format_value(option['base_stats'][stat])}"
                             for stat, label in STAT_NAMES.items())
            bonuses = [f"{STAT_LABELS[stat]} ×{format_value(value)}"
                       for stat, value in option["event_multipliers"].items()]
            if len(set(option["die_weights"].values())) > 1:
                bonuses.append("期中使用加權骰")
            rate = Decimal(option["base_success_rate"])
            bonuses.append(f"大事件成功率 {rate.normalize():%}")
            buff = " / ".join(bonuses)
            row, column = divmod(idx, 2)
            card = tk.Frame(grid_frame, bg="white", bd=2, relief="groove", padx=12, pady=6)
            card.grid(row=row, column=column, padx=8, pady=5, sticky="nsew")
            card.grid_columnconfigure(1, weight=1)
            card.grid_rowconfigure(0, weight=1)

            portrait = self.load_image("characters", f"char_{option['id']}_portrait.png")
            avatar = tk.Label(card, image=portrait, bg="white", borderwidth=0)
            avatar.grid(row=0, column=0, sticky="n", padx=(0, 10))

            info_frame = tk.Frame(card, bg="white")
            info_frame.grid(row=0, column=1, sticky="nsew")
            lines = (
                (f"{name} ｜ {col}", self.font_subtitle, "#2C3E50"),
                (f"初始：{stats}", self.font_small, "#2980B9"),
                (f"加成：{buff}", self.font_small, "#D35400"),
                (desc, self.font_small, "#555555"),
            )
            for content, font, color in lines:
                tk.Label(info_frame, text=content, font=font, bg="white", fg=color,
                         anchor="w", justify="left", wraplength=320).pack(fill="x")

            btn = tk.Button(
                card, text="選擇", font=self.font_btn, bg="#3498DB", fg="black", width=7, cursor="hand2",
                command=lambda student_id=option["id"]: self.on_select_character(student_id)
            )
            btn.grid(row=1, column=0, columnspan=2, sticky="e", pady=(4, 0))

    def on_select_character(self, student_id):
        result = self.submit_choice(student_id)
        if result is not None:
            self.student_id = result["student_id"]
            self.render_current_stage()

    def build_allocation_screen(self, step):
        total = step["points"]
        tk.Label(self.main_container, text=step["prompt"], font=self.font_title,
                 bg="#F5F3EF", fg="#2C3E50").pack(pady=20)
        self.remaining_pts = tk.IntVar(value=total)
        lbl_remain = tk.Label(self.main_container, font=self.font_subtitle,
                              bg="#F5F3EF", fg="black")
        lbl_remain.pack(pady=5)
        lbl_remain.config(text=f"剩餘可分配點數：{total} 點")

        panel = tk.Frame(self.main_container, bg="white", bd=2, relief="ridge", padx=40, pady=25)
        panel.pack(pady=15)
        self.alloc_vars = {option["id"]: tk.IntVar(value=0) for option in step["options"]}

        def adjust_point(key, delta, maximum):
            current = self.alloc_vars[key].get()
            remaining = self.remaining_pts.get()
            if not 0 <= current + delta <= maximum or remaining - delta < 0:
                return
            self.alloc_vars[key].set(current + delta)
            self.remaining_pts.set(remaining - delta)
            lbl_remain.config(text=f"剩餘可分配點數：{remaining - delta} 點")

        for option in step["options"]:
            key, maximum = option["id"], option["max_points"]
            row = tk.Frame(panel, bg="white")
            row.pack(fill="x", pady=6)
            icon = self.load_image("icons", ALLOCATION_ICONS[key])
            tk.Label(row, image=icon, bg="white", borderwidth=0).pack(side="left", padx=(0, 8))
            tk.Label(row, text=f"{option['text']}（最多 {maximum} 點）", font=self.font_subtitle,
                     bg="white", fg="black", width=24, anchor="w").pack(side="left")
            tk.Button(row, text="－", font=self.font_btn, fg="black", width=3,
                      command=lambda k=key, m=maximum: adjust_point(k, -1, m)).pack(side="left")
            tk.Label(row, textvariable=self.alloc_vars[key], font=self.font_subtitle,
                     bg="#ECF0F1", fg="black", width=5).pack(side="left")
            tk.Button(row, text="＋", font=self.font_btn, fg="black", width=3,
                      command=lambda k=key, m=maximum: adjust_point(k, 1, m)).pack(side="left")

        tk.Button(self.main_container, text="確認分配 ▶", font=self.font_btn,
                  bg="#27AE60", fg="black", width=24, height=2,
                  command=self.on_confirm_allocation).pack(pady=20)

    def on_confirm_allocation(self):
        allocation = {stat: value.get() for stat, value in self.alloc_vars.items()}
        if self.submit_choice(allocation) is not None:
            self.render_current_stage()

    # ==========================================
    # 畫面 D：通用事件介面 (大事件 4選1 / 隨機事件 2選1)
    # ==========================================
    def build_event_screen(self, stage_tag, title, desc, options, *, is_major, event_id):
        # 上半部：事件標題 + 美術插圖區 + 劇情文字
        top_box = tk.Frame(self.main_container, bg="#F5F3EF")
        top_box.pack(fill="x", padx=50, pady=15)

        tk.Label(top_box, text=stage_tag, font=self.font_subtitle, bg="#F5F3EF", fg="#8E44AD").pack(anchor="w")
        tk.Label(top_box, text=title, font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(anchor="w", pady=(2, 10))

        content_row = tk.Frame(top_box, bg="white", bd=1, relief="solid", padx=15, pady=15)
        content_row.pack(fill="x")

        if is_major:
            illustration = self.load_image("events", f"main_event_{event_id}.png")
            tk.Label(content_row, image=illustration, bg="white", borderwidth=0).pack(
                side="left", padx=(0, 20)
            )

        # 劇情描述文字框
        lbl_desc = tk.Label(
            content_row, text=desc, font=self.font_body, bg="white", fg="#333333",
            wraplength=520 if is_major else 810, justify="left", anchor="nw"
        )
        lbl_desc.pack(side="left", fill="both", expand=True)

        # 下半部：選項按鈕區
        btn_area = tk.Frame(self.main_container, bg="#F5F3EF")
        btn_area.pack(fill="both", expand=True, padx=50, pady=10)

        hint = "（大事件：將依據成功率判定成功或失敗）" if is_major else "（隨機事件：二選一直接觸發結果）"
        tk.Label(btn_area, text=f"請做出你的選擇 {hint}：", font=self.font_small, bg="#F5F3EF", fg="#7F8C8D").pack(anchor="w", pady=(0, 8))

        for option in options:
            btn = tk.Button(
                btn_area, text=option["text"], font=self.font_btn,
                bg="#34495E" if is_major else "#16A085", fg="black",
                anchor="w", padx=20, height=2, cursor="hand2",
                command=lambda choice_id=option["id"]: self.on_event_option_click(choice_id)
            )
            btn.pack(fill="x", pady=5)

    def on_event_option_click(self, choice_id):
        result = self.submit_choice(choice_id)
        if result is None:
            return
        lines = [result["text"]]
        if "success" in result:
            lines.insert(0, "成功！" if result["success"] else "失敗。")
        changes = [
            f"{STAT_LABELS[stat]} {'+' if delta > 0 else ''}{format_value(delta)}"
            for stat, delta in result["stat_changes"].items() if delta
        ]
        if changes:
            lines.append("、".join(changes))
        text = "\n".join(lines)
        if "success" in result:
            self.show_main_event_result(result["success"], text)
        else:
            messagebox.showinfo("事件結算", text)
            self.render_current_stage()

    def show_main_event_result(self, success, text):
        character = f"char_{self.student_id}"
        outcome = "success" if success else "fail"
        frames = [
            self.load_image("animations", character, f"{character}_{outcome}_{index}.png")
            for index in (1, 2)
        ]
        dialog = tk.Toplevel(self.root)
        dialog.title("事件結算")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.configure(bg="#F5F3EF")

        animated = tk.Label(dialog, image=frames[0], bg="#F5F3EF", borderwidth=0)
        animated.pack(padx=24, pady=(16, 8))
        tk.Label(dialog, text=text, font=self.font_body, bg="#F5F3EF", fg="black",
                 wraplength=460, justify="left").pack(padx=24, pady=8)

        def animate(index):
            nonlocal timer
            animated.config(image=frames[index])
            timer = dialog.after(280, animate, 1 - index)

        def close_result():
            dialog.after_cancel(timer)
            dialog.destroy()
            self.render_current_stage()

        timer = dialog.after(280, animate, 1)
        dialog.protocol("WM_DELETE_WINDOW", close_result)
        button = tk.Button(dialog, text="繼續", font=self.font_btn, fg="black", command=close_result)
        button.pack(pady=(8, 16))
        dialog.grab_set()
        button.focus_set()

    def build_midterm_dice_screen(self):
        frame = tk.Frame(self.main_container, bg="#F5F3EF")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="【期中考週結束】命運骰子時刻！", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=10)
        tk.Label(
            frame, text="揭曉期中骰點，分配本次獲得的額外點數。",
            font=self.font_body, bg="#F5F3EF", fg="#555555"
        ).pack(pady=5)

        idle = self.load_image("dice", "dice_idle.png")
        self.lbl_dice_result = tk.Label(frame, image=idle, bg="#F5F3EF", borderwidth=0)
        self.lbl_dice_result.pack(pady=20)

        self.btn_roll = tk.Button(
            frame, text="擲骰", font=self.font_subtitle,
            bg="#E67E22", fg="black", width=18, height=2, cursor="hand2",
            command=self.on_roll_dice
        )
        self.btn_roll.pack(pady=10)

    def on_roll_dice(self):
        self.btn_roll.config(state=tk.DISABLED)
        step = self.game.get_current_step()
        frames = [self.load_image("dice", f"dice_roll_{index}.png") for index in range(1, 9)]
        face = self.load_image("dice", f"dice_{step['rolled_points']}.png")

        def finish_roll():
            self.clear_container()
            self.build_allocation_screen(step)

        def animate(index):
            if index == 2 * len(frames):
                self.lbl_dice_result.config(image=face)
                self.lbl_dice_result.after(800, finish_roll)
                return
            self.lbl_dice_result.config(image=frames[index % len(frames)])
            self.lbl_dice_result.after(80, animate, index + 1)

        animate(0)

    def build_summary_screen(self, step):
        ending = step["ending"]
        tk.Label(self.main_container, text="🎓 學期結束：政大期末成績單與稱號總結", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=15)

        # 成績表格區 (對應五位教授)
        table_frame = tk.Frame(self.main_container, bg="white", bd=2, relief="groove", padx=20, pady=8)
        table_frame.pack(padx=50, fill="x")
        table_frame.grid_anchor("center")

        headers = ("授課教授", "課程特色（涼／甜）", "人物介紹")
        widths = (16, 16, 30)
        for column, (header, width) in enumerate(zip(headers, widths)):
            tk.Label(table_frame, text=header, font=self.font_btn, bg="#ECF0F1",
                     fg="#2C3E50", width=width, pady=6).grid(row=0, column=column, padx=2, pady=2)

        for row, professor in enumerate(step["exam_results"], start=1):
            values = (
                professor["name"],
                f"涼{professor['ease']} / 甜{professor['sweetness']}",
                professor["description"],
            )
            for column, (value, width) in enumerate(zip(values, widths)):
                tk.Label(table_frame, text=value, font=self.font_body, bg="white", fg="#333333",
                         width=width, wraplength=300, pady=2).grid(row=row, column=column, padx=2, pady=2)

        social = stat_tier(ending["stats"][SOCIAL])
        fitness = stat_tier(ending["stats"][FITNESS], stat=FITNESS)
        filename = f"cert_{ending['academic_tier']}_{social}_{fitness}.png"
        certificate = self.load_image("certificates", "endings", filename)
        canvas = tk.Canvas(self.main_container, width=600, height=216,
                           highlightthickness=0, borderwidth=0)
        canvas.pack(pady=12)
        canvas.create_image(0, 0, anchor="nw", image=certificate)
        labels = " ｜ ".join(ending["labels"])
        canvas.create_text(242, 166, width=400, justify="center", font=self.font_small,
                           fill="#382818", text=f"學期總平均：{ending['score']:.2f} 分\n{labels}")

        # 重新遊玩按鈕
        tk.Button(
            self.main_container, text="再玩一局 ↻", font=self.font_btn,
            bg="#2C3E50", fg="black", width=16, height=2, cursor="hand2",
            command=self.restart_game
        ).pack(pady=5)

    def restart_game(self):
        self.show_start = True
        self.render_current_stage()


if __name__ == "__main__":
    root = tk.Tk()
    app = BossyProfessorGameUI(root)
    root.mainloop()
