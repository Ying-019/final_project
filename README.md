# 霸道教授愛上我

以政大校園生活為背景的文字冒險遊戲。玩家從六位學生中選擇一位角色，在課業、感情、社團和健身之間分配點數，經歷系烤、聖誕市集等校園事件，最後取得學期成績、結局評語和獎狀。

## 如何執行

需要 Python 3.10 以上。圖形介面使用 Python 標準函式庫的 Tkinter，請使用包含 Tkinter 的 Python 安裝。

下載並解壓縮專案後，在同時包含 `game/`、`data/` 和 `assets/` 的專案根目錄開啟終端機。

**macOS／Linux**

```bash
python3 -m game.game_interface
```

**Windows**

```powershell
py -m game.game_interface
```

也可以在終端機試玩。加上 `--debug` 可查看成功率和實際數值變化，`--seed` 則可用來重現相同操作下的隨機結果。

```bash
python3 -m game.main
python3 -m game.main --debug --seed 42
```

Windows 可將上述指令中的 `python3` 換成 `py`。

## 遊戲流程

1. 選擇角色，分配開學的 10 點能力值。
2. 依序經歷大事件 1、隨機事件 1、大事件 2 和隨機事件 2。
3. 期中擲骰，分配新獲得的 1～6 點。
4. 完成大事件 3 和隨機事件 3，查看學期成績與結局。

角色倍率會影響事件中的能力值或教授好感度變動。大事件會依成功率抽出成敗，隨機事件則直接套用所選選項的結果。期末依學期成績、社交和體魄選出 27 種評語之一，並依劇情進度顯示標籤。

## 專案結構

| 路徑 | 用途 |
|---|---|
| [`game/engine.py`](game/engine.py) | 串起選角、配點、事件與結局，處理介面傳入的選擇。 |
| [`game/game_interface.py`](game/game_interface.py)、[`game/main.py`](game/main.py) | Tkinter 圖形介面與終端機試玩入口。 |
| [`game/data_loader.py`](game/data_loader.py)、[`game/models.py`](game/model.py)、[`game/state.py`](game/state.py)、[`game/constants.py`](game/constants.py) | 載入與驗證資料，定義資料結構、當局狀態與共用常數。 |
| [`game/allocation.py`](game/allocation.py)、[`game/dice.py`](game/dice.py)、[`game/events.py`](game/events.py)、[`game/rules.py`](game/rules.py) | 處理配點、隨機判定、事件結算與數值變動。 |
| [`game/scoring.py`](game/scoring.py)、[`game/ending.py`](game/ending.py) | 計算學期成績、分級並查出對應的評語與標籤。 |
| [`data/`](data/) | 角色、教授、事件與結局的 JSON 資料。 |
| [`assets/`](assets/) | 封面、頭像、事件插圖、動畫與獎狀。 |
| [`tests/`](tests/) | 驗證規則、成績、事件、結局與整局流程的自動化測試。 |
| [`game_rules.md`](game_rules.md) | 遊戲規則與事件文案。 |

## 執行測試

在專案根目錄執行：

```bash
python3 -m unittest discover -s tests
```
