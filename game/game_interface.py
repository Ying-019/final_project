import tkinter as tk
from tkinter import ttk, messagebox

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

        # --- UI 暫存顯示資料 (未來由邏輯組動態更新) ---
        self.current_stage_idx = 0
        self.timeline = [
            "START",       # 0: 開始畫面
            "SELECT_CHAR", # 1: 選擇角色
            "ALLOC_PRE",   # 2: 開學分配 (10點)
            "MAJOR_1",     # 3: 大事件 1 (社團聯展)
            "RANDOM_1",    # 4: 隨機事件 1
            "MAJOR_2",     # 5: 大事件 2 (系烤)
            "RANDOM_2",    # 6: 隨機事件 2
            "ALLOC_MID",   # 7: 期中分配 (骰子+重分配)
            "MAJOR_3",     # 8: 大事件 3 (打破聖誕魔咒)
            "RANDOM_3",    # 9: 隨機事件 3
            "SUMMARY"      # 10: 期末總結
        ]

        # 假資料用於顯示介面數值
        self.ui_stats = {
            "name": "尚未選擇",
            "college": "-",
            "intel": 0,
            "charm": 0,
            "social": 0,
            "body": 0,
            "prof_affection": 30
        }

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
            self.top_bar, text="角色：李家綺 (外語學院)", 
            fg="white", bg="#2C3E50", font=self.font_subtitle
        )
        self.lbl_char_info.pack(side="left", padx=20, pady=12)

        self.lbl_stats = tk.Label(
            self.top_bar, 
            text="智力: 12/25  |  桃花: 14/25  |  社交: 14/25  |  體魄: 12/25  |  教授好感: 30/50",
            fg="#F1C40F", bg="#2C3E50", font=self.font_body
        )
        self.lbl_stats.pack(side="right", padx=20, pady=12)

    def update_top_bar(self):
        s = self.ui_stats
        self.lbl_char_info.config(text=f"角色：{s['name']}（{s['college']}）")
        self.lbl_stats.config(
            text=f"智力: {s['intel']}/25  |  桃花: {s['charm']}/25  |  社交: {s['social']}/25  |  體魄: {s['body']}/25  |  教授好感: {s['prof_affection']}/50"
        )

    # ==========================================
    # 2. 畫面切換控制器
    # ==========================================
    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def next_stage(self):
        if self.current_stage_idx < len(self.timeline) - 1:
            self.current_stage_idx += 1
            self.render_current_stage()

    def render_current_stage(self):
        self.clear_container()
        stage = self.timeline[self.current_stage_idx]

        # 控制頂部狀態列是否顯示
        if stage in ["START", "SELECT_CHAR"]:
            self.top_bar.pack_forget()
        else:
            self.top_bar.pack(side="top", fill="x", before=self.main_container)
            self.update_top_bar()

        # 路由到對應的 UI 畫面
        if stage == "START":
            self.build_start_screen()
        elif stage == "SELECT_CHAR":
            self.build_select_char_screen()
        elif stage == "ALLOC_PRE":
            self.build_allocation_screen(mode="PRE")
        elif stage == "MAJOR_1":
            self.build_event_screen(
                stage_tag="【大事件 1 / 3】",
                title="陰雨綿綿的九月政大社團聯展來了！",
                desc="四維道上撐滿了雨傘，各社團學長姐熱情招攬。你選擇逛還是不逛呢？",
                options=[
                    "選項 1：不參加社團，四維道右轉進入總圖",
                    "選項 2：躍躍欲試，上台大展長才",
                    "選項 3：鼓起勇氣跟心儀的學姐/學長要 IG",
                    "選項 4：管他社團，直奔健身房練腿"
                ],
                is_major=True
            )
        elif stage == "RANDOM_1":
            self.build_event_screen(
                stage_tag="【隨機事件 1 / 3】",
                title="校園突發事件（範例：政大馬拉松表單）",
                desc="你在系群看到政大馬拉松報名表單，距離截止只剩一小時，去不去？",
                options=[
                    "選項 1：報名跑完！展現健身房的成果",
                    "選項 2：果斷不去，在宿舍睡到飽"
                ],
                is_major=False
            )
        elif stage == "MAJOR_2":
            self.build_event_screen(
                stage_tag="【大事件 2 / 3】",
                title="一年一度的系烤之夜！",
                desc="木柵的夜晚微涼，烤肉香飄滿整個河堤烤場，你要怎麼度過今晚？",
                options=[
                    "選項 1：嚴肅拒絕，前往中正圖書館衝刺期中考",
                    "選項 2：擔任烤肉員，把完美熟度的肉片跟吐司給心儀對象",
                    "選項 3：主動負責扛烤肉器材過道南橋",
                    "選項 4：主動當炒熱氣氛的嗨咖"
                ],
                is_major=True
            )
        elif stage == "RANDOM_2":
            self.build_event_screen(
                stage_tag="【隨機事件 2 / 3】",
                title="校園突發事件（範例：七折撈宵夜局）",
                desc="朋友晚上十點突然揪你去吃海底撈七折宵夜場，去還是不去？",
                options=[
                    "選項 1：吃爆！管他明天早八",
                    "選項 2：說自己有事，實際上是去圖書館偷卷"
                ],
                is_major=False
            )
        elif stage == "ALLOC_MID":
            self.build_midterm_dice_screen()
        elif stage == "MAJOR_3":
            self.build_event_screen(
                stage_tag="【大事件 3 / 3】",
                title="耶誕城與政大聖誕週：提前打破大二聖誕魔咒！",
                desc="十二月的政大充滿節日氣息，傳說大一沒脫單就會中大二聖誕魔咒...",
                options=[
                    "選項 1：拒當戀愛腦！書本才是我的真愛",
                    "選項 2：約出心儀的同學逛聖誕市集",
                    "選項 3：和同系同學前往聖誕表演早早卡位第一排",
                    "選項 4：健身房才是我最好的朋友"
                ],
                is_major=True
            )
        elif stage == "RANDOM_3":
            self.build_event_screen(
                stage_tag="【隨機事件 3 / 3】",
                title="校園突發事件（範例：馬英九還我傘）",
                desc="期末週雨下得跟倒的一樣，你走在中正圖書館門口發現傘被偷了！",
                options=[
                    "選項 1：問旁邊路人能不能借撐，順便要聯絡方式",
                    "選項 2：直接淋雨衝回山上宿舍"
                ],
                is_major=False
            )
        elif stage == "SUMMARY":
            self.build_summary_screen()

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
            command=self.next_stage
        )
        btn_start.pack(pady=25)

    # ==========================================
    # 畫面 B：選擇角色 (6位角色卡片排版)
    # ==========================================
    def build_select_char_screen(self):
        tk.Label(
            self.main_container, text="第一步：選擇你的政大學生角色",
            font=self.font_title, bg="#F5F3EF", fg="#2C3E50"
        ).pack(pady=15)

        grid_frame = tk.Frame(self.main_container, bg="#F5F3EF")
        grid_frame.pack(padx=30, pady=5, fill="both", expand=True)

        characters = [
            ("角色 A：李家綺", "外語學院", "智12 桃14 社14 體12", "社交*2 / 教授好感*1.5", "中規中矩認真學生，想加入爵士音樂社"),
            ("角色 B：林嘉豪", "法學院", "智21 桃9 社7 體13", "智*1.5 體*2 / 桃*0.5 社*0.5", "行為難懂的怪人，成績好但不討教授喜歡"),
            ("角色 C：顧北辰", "外語學院", "智10 桃13 社18 體11", "社*2 桃*2 好感*1.5 / 智*0.5", "油嘴滑舌滿嘴跑火車，擅長合理化翹課"),
            ("角色 D：王婉婷", "國務院", "智15 桃18 社14 體7", "社*1.5 智*1.5 / 好感*0.8", "受人追捧愛跑活動，但體弱容易感冒缺課"),
            ("角色 E：侯里燮", "社科院", "智11 桃10 社10 體20", "大事件70% / 骰子>=4機率2倍", "上課都在看盤，下課把虧的錢發洩在健身"),
            ("角色 F：王子（穿越版）", "商學院", "智19 桃10 社11 體9", "好感*2 智*1.5 / 社*0.5", "天崩開局穿越整頓顧北辰，目標四年書卷獎")
        ]

        for idx, (name, col, stats, buff, desc) in enumerate(characters):
            row, column = divmod(idx, 2)
            card = tk.Frame(grid_frame, bg="white", bd=2, relief="groove", padx=15, pady=10)
            card.grid(row=row, column=column, padx=12, pady=8, sticky="nsew")
            grid_frame.grid_columnconfigure(column, weight=1)

            # 左側預留給美術放角色頭像
            avatar = tk.Label(card, text="頭像\n預留", width=7, height=4, bg="#EAECEE", fg="#7F8C8D", font=self.font_small)
            avatar.pack(side="left", padx=(0, 12))

            # 中間文字區
            info_frame = tk.Frame(card, bg="white")
            info_frame.pack(side="left", fill="both", expand=True)

            tk.Label(info_frame, text=f"{name} ｜ {col}", font=self.font_subtitle, bg="white", fg="#2C3E50", anchor="w").pack(fill="x")
            tk.Label(info_frame, text=f"初始：{stats}", font=self.font_small, bg="white", fg="#2980B9", anchor="w").pack(fill="x")
            tk.Label(info_frame, text=f"加成：{buff}", font=self.font_small, bg="white", fg="#D35400", anchor="w").pack(fill="x")
            tk.Label(info_frame, text=desc, font=self.font_small, bg="white", fg="#555555", anchor="w").pack(fill="x")

            # 右側選擇按鈕
            btn = tk.Button(
                card, text="選擇", font=self.font_btn, bg="#3498DB", fg="white", width=7, cursor="hand2",
                command=lambda n=name, c=col: self.on_select_character(n, c)
            )
            btn.pack(side="right", padx=(10, 0))

    def on_select_character(self, name, college):
        # TODO: 邏輯組在此載入該角色的真實初始數值與倍率
        self.ui_stats["name"] = name.split("：")[1]
        self.ui_stats["college"] = college
        self.next_stage()

    # ==========================================
    # 畫面 C：開學前能力分配 (10點：當卷王/談感情/玩社團/去擼鐵)
    # ==========================================
    def build_allocation_screen(self, mode="PRE", bonus_points=10):
        title_text = "開學前規劃：分配你的 10 點精力" if mode == "PRE" else f"期中調整：獲得 {bonus_points} 點新精力並可重配"
        tk.Label(self.main_container, text=title_text, font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=20)

        self.remaining_pts = tk.IntVar(value=bonus_points)
        lbl_remain = tk.Label(
            self.main_container, text=f"剩餘可分配點數：{bonus_points} 點",
            font=self.font_subtitle, bg="#F5F3EF", fg="#E74C3C"
        )
        lbl_remain.pack(pady=5)

        panel = tk.Frame(self.main_container, bg="white", bd=2, relief="ridge", padx=40, pady=25)
        panel.pack(pady=15)

        # 企劃需求：不直接寫智力/桃花/社交/體魄，改寫行動選項
        actions = [
            ("📚 當卷王（精進課業）", "intel"),
            ("💘 談感情（經營魅力）", "charm"),
            ("🎸 玩社團（拓展人脈）", "social"),
            ("🏋️ 去擼鐵（鍛鍊體能）", "body")
        ]

        self.alloc_vars = {key: tk.IntVar(value=0) for _, key in actions}

        def adjust_point(key, delta):
            cur = self.alloc_vars[key].get()
            rem = self.remaining_pts.get()
            if delta > 0 and rem > 0:
                self.alloc_vars[key].set(cur + 1)
                self.remaining_pts.set(rem - 1)
            elif delta < 0 and cur > 0:
                self.alloc_vars[key].set(cur - 1)
                self.remaining_pts.set(rem + 1)
            lbl_remain.config(text=f"剩餘可分配點數：{self.remaining_pts.get()} 點")

        for idx, (label_text, key) in enumerate(actions):
            row_f = tk.Frame(panel, bg="white")
            row_f.pack(fill="x", pady=12)

            tk.Label(row_f, text=label_text, font=self.font_subtitle, bg="white", width=22, anchor="w").pack(side="left")

            tk.Button(
                row_f, text="－", font=self.font_btn, width=3,
                command=lambda k=key: adjust_point(k, -1)
            ).pack(side="left", padx=10)

            tk.Label(row_f, textvariable=self.alloc_vars[key], font=self.font_subtitle, bg="#ECF0F1", width=5).pack(side="left")

            tk.Button(
                row_f, text="＋", font=self.font_btn, width=3,
                command=lambda k=key: adjust_point(k, 1)
            ).pack(side="left", padx=10)

        btn_confirm = tk.Button(
            self.main_container, text="確認分配並進入學期 ▶", font=self.font_btn,
            bg="#27AE60", fg="white", width=24, height=2, cursor="hand2",
            command=self.on_confirm_allocation
        )
        btn_confirm.pack(pady=20)

    def on_confirm_allocation(self):
        if self.remaining_pts.get() > 0:
            messagebox.showwarning("提示", "你還有點數沒有分配完喔！")
            return
        # TODO: 邏輯組將 self.alloc_vars 的加點寫入角色屬性並檢查滿25分觸發任務
        self.next_stage()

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

        for idx, opt_text in enumerate(options):
            btn = tk.Button(
                btn_area, text=opt_text, font=self.font_btn,
                bg="#34495E" if is_major else "#16A085", fg="white",
                anchor="w", padx=20, height=2, cursor="hand2",
                command=lambda i=idx, t=opt_text: self.on_event_option_click(i, t, is_major)
            )
            btn.pack(fill="x", pady=5)

    def on_event_option_click(self, option_idx, option_text, is_major):
        # TODO: 邏輯組在此計算成功率(50%或70%)、加減屬性與好感度，並回傳結果文字
        demo_result = f"你選擇了：{option_text}\n\n【事件結果顯示區】\n判定成功！對應屬性已更新（此處文字將由邏輯組動態填入）。"
        messagebox.showinfo("事件結算", demo_result)
        self.next_stage()

    # ==========================================
    # 畫面 E：期中考後骰子與重分配介面
    # ==========================================
    def build_midterm_dice_screen(self):
        frame = tk.Frame(self.main_container, bg="#F5F3EF")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="【期中考週結束】命運骰子時刻！", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=10)
        tk.Label(
            frame, text="擲出一顆骰子決定期中後獲得的額外點數，並可重新調整原始分配！",
            font=self.font_body, bg="#F5F3EF", fg="#555555"
        ).pack(pady=5)

        self.lbl_dice_result = tk.Label(
            frame, text="🎲 ？", font=("Microsoft JhengHei", 36, "bold"),
            bg="white", fg="#E67E22", width=6, height=2, relief="ridge"
        )
        self.lbl_dice_result.pack(pady=20)

        self.btn_roll = tk.Button(
            frame, text="點擊擲骰子！", font=self.font_subtitle,
            bg="#E67E22", fg="white", width=18, height=2, cursor="hand2",
            command=self.on_roll_dice
        )
        self.btn_roll.pack(pady=10)

    def on_roll_dice(self):
        # TODO: 邏輯組依角色(如角色E機率1:2)決定骰子點數
        rolled_points = 5  # 介面展示用假點數
        self.lbl_dice_result.config(text=f"🎲 {rolled_points} 點")
        messagebox.showinfo("骰子結果", f"你擲出了 {rolled_points} 點！接下來進入期中點數分配畫面。")
        self.clear_container()
        self.build_allocation_screen(mode="MID", bonus_points=rolled_points)

    # ==========================================
    # 畫面 F：期末總結與五位教授成績單 + 最終稱號
    # ==========================================
    def build_summary_screen(self):
        tk.Label(self.main_container, text="🎓 學期結束：政大期末成績單與稱號總結", font=self.font_title, bg="#F5F3EF", fg="#2C3E50").pack(pady=15)

        # 成績表格區 (對應五位教授)
        table_frame = tk.Frame(self.main_container, bg="white", bd=2, relief="groove", padx=20, pady=15)
        table_frame.pack(padx=50, fill="x")

        headers = ["授課教授", "課程特色 (涼/甜)", "教授好感度", "期末考成績", "單科總評"]
        for c, h in enumerate(headers):
            tk.Label(table_frame, text=h, font=self.font_btn, bg="#ECF0F1", fg="#2C3E50", width=16, pady=6).grid(row=0, column=c, padx=2, pady=2)

        # 介面展示用假資料 (未來由邏輯組代入五位教授公式結果)
        prof_rows = [
            ("教授甲：梅友墘", "涼3 / 甜4", "38", "92", "85.0"),
            ("教授乙：柳如煙", "涼1 / 甜1", "25", "60", "51.0"),
            ("教授丙：林嘉菇", "涼5 / 甜5", "46", "100 (封頂)", "96.5"),
            ("教授丁：傅布啟", "涼2 / 甜4", "34", "88", "79.0"),
            ("教授戊：莊家盈", "涼4 / 甜3", "40", "85", "81.2")
        ]

        for r, row_data in enumerate(prof_rows, start=1):
            for c, val in enumerate(row_data):
                tk.Label(table_frame, text=val, font=self.font_body, bg="white", fg="#333333", width=16, pady=5).grid(row=r, column=c, padx=2, pady=2)

        # 總平均與標籤總結區
        result_box = tk.Frame(self.main_container, bg="#FCF3CF", bd=2, relief="ridge", padx=25, pady=15)
        result_box.pack(padx=50, pady=15, fill="x")

        tk.Label(
            result_box, text="學期總平均：78.5 分  ｜  學業判定：【過！】",
            font=self.font_subtitle, bg="#FCF3CF", fg="#B7950B"
        ).pack(anchor="w")

        tk.Label(
            result_box, text="屬性標籤：社交【一般】 ｜ 體魄【高】 ｜ 桃花【單身萬歲】",
            font=self.font_body, bg="#FCF3CF", fg="#2C3E50"
        ).pack(anchor="w", pady=4)

        tk.Label(
            result_box, text="最終稱號：★ 健康陽光歐趴生 ★",
            font=("Microsoft JhengHei", 18, "bold"), bg="#FCF3CF", fg="#C0392B"
        ).pack(anchor="w", pady=5)

        # 重新遊玩按鈕
        tk.Button(
            self.main_container, text="再玩一局 ↻", font=self.font_btn,
            bg="#2C3E50", fg="white", width=16, height=2, cursor="hand2",
            command=self.restart_game
        ).pack(pady=5)

    def restart_game(self):
        self.current_stage_idx = 0
        self.render_current_stage()


if __name__ == "__main__":
    root = tk.Tk()
    app = BossyProfessorGameUI(root)
    root.mainloop()