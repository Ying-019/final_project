import tkinter as tk
from tkinter import messagebox
from decimal import Decimal

if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from game.constants import AFFECTION_MAX, PROFESSOR_AFFECTION, STAT_MAX, STAT_NAMES
from game.data_loader import DataLoadError
from game.engine import Game, GameError


STAT_LABELS = {**STAT_NAMES, PROFESSOR_AFFECTION: "教授好感度"}


def format_value(value):
    return str(int(value)) if value == int(value) else str(value)

class BossyProfessorGameUI:
    def __init__(self, root):
        self.root = root
        self.root.title("霸道教授愛上我 - 政大生存模擬器")
        self.root.geometry("960x680")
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
        self.lbl_stats.pack(side="right", padx=20, pady=12)

    def update_top_bar(self, step):
        student = step["student"]
        self.lbl_char_info.config(text=f"角色：{student['name']}（{student['college']}）")
        stats = [
            f"{label}: {format_value(step['stats'][stat])}/{STAT_MAX}"
            for stat, label in STAT_NAMES.items()
        ]
        stats.append(f"教授好感: {format_value(step['affection'])}/{AFFECTION_MAX}")
        self.lbl_stats.config(text="  |  ".join(stats))

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def start_game(self):
        try:
            self.game.start()
        except (DataLoadError, ValueError) as error:
            messagebox.showerror("無法開始遊戲", str(error))
            return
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
            )

    # ==========================================
    # 畫面 A：開始畫面
    # ==========================================
    def build_start_screen(self):
        frame = tk.Frame(self.main_container, bg="#F5F3EF")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        # 預留給美術組放主視覺圖的區塊
        art_placeholder = tk.Label(
            frame, text="【美術組主視覺預留區 600x260】\n《霸道教授愛上我》封面插畫",
            width=65, height=12, bg="#D5D8DC", fg="#566573", font=self.font_subtitle, relief="ridge"
        )
        art_placeholder.pack(pady=15)

        tk.Label(frame, text="霸道教授愛上我", font=("Microsoft JhengHei", 28, "bold"), bg="#F5F3EF", fg="#2C3E50").pack(pady=5)
        tk.Label(frame, text="政大一學期生存與戀愛模擬器", font=self.font_subtitle, bg="#F5F3EF", fg="#7F8C8D").pack(pady=5)

        btn_start = tk.Button(
            frame, text="開始新學期 ▶", font=("Microsoft JhengHei", 14, "bold"),
            bg="#E74C3C", fg="white", width=20, height=2, cursor="hand2",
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

            avatar = tk.Label(card, text="頭像\n預留", width=7, height=4,
                              bg="#EAECEE", fg="#7F8C8D", font=self.font_small)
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
                card, text="選擇", font=self.font_btn, bg="#3498DB", fg="white", width=7, cursor="hand2",
                command=lambda student_id=option["id"]: self.on_select_character(student_id)
            )
            btn.grid(row=1, column=0, columnspan=2, sticky="e", pady=(4, 0))

    def on_select_character(self, student_id):
        if self.submit_choice(student_id) is not None:
            self.render_current_stage()

    def build_allocation_screen(self, step):
        total = step["points"]
        tk.Label(self.main_container, text=step["prompt"], font=self.font_title,
                 bg="#F5F3EF", fg="#2C3E50").pack(pady=20)
        self.remaining_pts = tk.IntVar(value=total)
        lbl_remain = tk.Label(self.main_container, font=self.font_subtitle,
                              bg="#F5F3EF", fg="#E74C3C")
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
            row.pack(fill="x", pady=12)
            tk.Label(row, text=f"{option['text']}（最多 {maximum} 點）", font=self.font_subtitle,
                     bg="white", width=24, anchor="w").pack(side="left")
            tk.Button(row, text="－", font=self.font_btn, width=3,
                      command=lambda k=key, m=maximum: adjust_point(k, -1, m)).pack(side="left")
            tk.Label(row, textvariable=self.alloc_vars[key], font=self.font_subtitle,
                     bg="#ECF0F1", width=5).pack(side="left")
            tk.Button(row, text="＋", font=self.font_btn, width=3,
                      command=lambda k=key, m=maximum: adjust_point(k, 1, m)).pack(side="left")

        tk.Button(self.main_container, text="確認分配 ▶", font=self.font_btn,
                  bg="#27AE60", fg="white", width=24, height=2,
                  command=self.on_confirm_allocation).pack(pady=20)

    def on_confirm_allocation(self):
        allocation = {stat: value.get() for stat, value in self.alloc_vars.items()}
        if self.submit_choice(allocation) is not None:
            self.render_current_stage()

    # ==========================================
    # 畫面 D：通用事件介面 (大事件 4選1 / 隨機事件 2選1)
    # ==========================================
    def build_event_screen(self, stage_tag, title, desc, options, is_major=True):
        # 上半部：事件標題 + 美術插圖區 + 劇情文字
        top_box = tk.Frame(self.main_container, bg="#F5F3EF")
        top_box.pack(fill="x", padx=50, pady=15)

        tk.Label(top_box, text=stage_tag, font=self.font_subtitle, bg="#F5F3EF", fg="#8E44AD").pack(anchor="w")
        tk.Label(top_box, text=title, font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(anchor="w", pady=(2, 10))

        content_row = tk.Frame(top_box, bg="white", bd=1, relief="solid", padx=15, pady=15)
        content_row.pack(fill="x")

        # 美術事件插圖預留框
        art_box = tk.Label(
            content_row, text="【美術事件插圖】\n260 x 160", width=28, height=8,
            bg="#D6EAF8", fg="#2874A6", font=self.font_small
        )
        art_box.pack(side="left", padx=(0, 20))

        # 劇情描述文字框
        lbl_desc = tk.Label(
            content_row, text=desc, font=self.font_body, bg="white", fg="#333333",
            wraplength=520, justify="left", anchor="nw"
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
                bg="#34495E" if is_major else "#16A085", fg="white",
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
        messagebox.showinfo("事件結算", "\n".join(lines))
        self.render_current_stage()

    def build_midterm_dice_screen(self):
        frame = tk.Frame(self.main_container, bg="#F5F3EF")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="【期中考週結束】命運骰子時刻！", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=10)
        tk.Label(
            frame, text="揭曉期中骰點，分配本次獲得的額外點數。",
            font=self.font_body, bg="#F5F3EF", fg="#555555"
        ).pack(pady=5)

        self.lbl_dice_result = tk.Label(
            frame, text="🎲 ？", font=("Microsoft JhengHei", 36, "bold"),
            bg="white", fg="#E67E22", width=6, height=2, relief="ridge"
        )
        self.lbl_dice_result.pack(pady=20)

        self.btn_roll = tk.Button(
            frame, text="揭曉骰點", font=self.font_subtitle,
            bg="#E67E22", fg="white", width=18, height=2, cursor="hand2",
            command=self.on_roll_dice
        )
        self.btn_roll.pack(pady=10)

    def on_roll_dice(self):
        step = self.game.get_current_step()
        rolled_points = step["rolled_points"]
        messagebox.showinfo("骰子結果", f"你擲出了 {rolled_points} 點！")
        self.clear_container()
        self.build_allocation_screen(step)

    def build_summary_screen(self, step):
        ending = step["ending"]
        tk.Label(self.main_container, text="🎓 學期結束：政大期末成績單與稱號總結", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=15)

        # 成績表格區 (對應五位教授)
        table_frame = tk.Frame(self.main_container, bg="white", bd=2, relief="groove", padx=20, pady=15)
        table_frame.pack(padx=50, fill="x")

        headers = ["授課教授", "課程特色（涼／甜）", "期末考成績"]
        for c, h in enumerate(headers):
            tk.Label(table_frame, text=h, font=self.font_btn, bg="#ECF0F1", fg="#2C3E50", width=16, pady=6).grid(row=0, column=c, padx=2, pady=2)

        prof_rows = [
            (exam["name"], f"涼{exam['ease']} / 甜{exam['sweetness']}", f"{exam['score']:.2f}")
            for exam in step["exam_results"]
        ]

        for r, row_data in enumerate(prof_rows, start=1):
            for c, val in enumerate(row_data):
                tk.Label(table_frame, text=val, font=self.font_body, bg="white", fg="#333333", width=16, pady=5).grid(row=r, column=c, padx=2, pady=2)

        # 總平均與標籤總結區
        result_box = tk.Frame(self.main_container, bg="#FCF3CF", bd=2, relief="ridge", padx=25, pady=15)
        result_box.pack(padx=50, pady=15, fill="x")

        tk.Label(
            result_box, text=f"學期總平均：{ending['score']:.2f} 分  ｜  學業判定：【{ending['academic_label']}】",
            font=self.font_subtitle, bg="#FCF3CF", fg="#B7950B"
        ).pack(anchor="w")

        tk.Label(
            result_box, text="結局標籤：" + " ｜ ".join(ending["labels"]),
            font=self.font_body, bg="#FCF3CF", fg="#2C3E50"
        ).pack(anchor="w", pady=4)

        tk.Label(
            result_box, text=f"最終稱號：★ {ending['comment']} ★",
            font=("Microsoft JhengHei", 18, "bold"), bg="#FCF3CF", fg="#C0392B"
        ).pack(anchor="w", pady=5)

        # 重新遊玩按鈕
        tk.Button(
            self.main_container, text="再玩一局 ↻", font=self.font_btn,
            bg="#2C3E50", fg="white", width=16, height=2, cursor="hand2",
            command=self.restart_game
        ).pack(pady=5)

    def restart_game(self):
        self.show_start = True
        self.render_current_stage()


if __name__ == "__main__":
    root = tk.Tk()
    app = BossyProfessorGameUI(root)
    root.mainloop()
