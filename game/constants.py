"""遊戲流程與共用規則的固定數值。"""

from decimal import Decimal

# 能力值與教授好感度
STAT_MIN = 0
STAT_MAX = 25
AFFECTION_MIN = 0
AFFECTION_INITIAL = 30
AFFECTION_MAX = 50

# 考試與學期成績
BASE_EXAM_SCORE = 80
MAX_EXAM_SCORE = 100
MAX_SEMESTER_SCORE = 100
EXAM_SCORE_WEIGHT = Decimal("0.25")
PASS_SCORE = 65
HONORS_SCORE = 88

# 開學配點與期中骰子
INITIAL_ALLOCATION_POINTS = 10
MIDTERM_DIE_FACES = (1, 2, 3, 4, 5, 6)

# 大事件成功率以 0 到 1 表示
DEFAULT_MAJOR_EVENT_SUCCESS_RATE = Decimal("0.50")
MAX_STAT_SUCCESS_RATE_BONUS = Decimal("0.10")
MAX_MAJOR_EVENT_SUCCESS_RATE = Decimal("1")

# 能力鍵與 JSON 資料一致，配點時顯示對應的行動名稱。
INTELLIGENCE = "intelligence"
ROMANCE = "romance"
SOCIAL = "social"
FITNESS = "fitness"
PROFESSOR_AFFECTION = "professor_affection"

STAT_NAMES = {
    INTELLIGENCE: "智力",
    ROMANCE: "桃花",
    SOCIAL: "社交",
    FITNESS: "體魄",
}
ALLOCATION_LABELS = {
    INTELLIGENCE: "當卷王",
    ROMANCE: "談感情",
    SOCIAL: "玩社團",
    FITNESS: "去擼鐵",
}

# 字典的排列順序即為遊戲流程。
STAGE_NAMES = {
    "character_selection": "選擇角色",
    "initial_allocation": "開學分配能力值",
    "main_event_1": "大事件 1",
    "random_event_1": "隨機事件 1",
    "main_event_2": "大事件 2",
    "random_event_2": "隨機事件 2",
    "midterm_allocation": "期中考後分配能力值",
    "main_event_3": "大事件 3",
    "random_event_3": "隨機事件 3",
    "summary": "總結",
}
STAGE_ORDER = tuple(STAGE_NAMES)
