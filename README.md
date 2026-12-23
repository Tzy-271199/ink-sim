# 墨珠模拟器

在 9×9 棋盘上倾斜棋盘，让墨珠在 12 步内停在靶心 (4, 4)。需要 Python 3.8 或更高版本，仅使用标准库。

```bash
python ink_sim.py --demo
python ink_sim.py --seed 0 --actions R.D. --svg path.svg
```

每步输出一行 JSON。演示默认生成 ink_trail.svg，用浏览器打开即可查看轨迹。U、D、L、R 分别向上、下、左、右倾斜，点号表示放平，墨珠仍可能滑行。

训练时用 reset(seed) 获取初始状态，再用 step(action) 获取新状态、奖励、是否结束和得分信息。可用种子 0–11 训练，12–15 测试，测试平均分达到 100 分时停止训练。
