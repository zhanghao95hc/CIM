# SRAM 数字存算一体技术演进公开课

课程改编自[本项目的演进专题](../reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md)，证据截至 2026 年 12 月 10 日。各对照的原值、条件和出处保存在[数值台账](../research/evolution/ppa_comparisons.csv)。课程以计算路径为主，第二章回到 1992 年，后半部分按数据流、精度、保护和宏实现分支讲解。章节中的年份可能重叠。

[完整视频](../output/video/SRAM_DCIM_技术演进公开课.mp4)带八个章节标记和画面字幕。[讲义](../output/video/章节与讲义.md)逐镜列出时间和出处。[分章文件夹](../output/video/分章视频/)可直接单独播放。若播放器重复叠加字幕，关闭外部字幕轨即可。

## 边看边算

| 时间 | 先暂停，自己推一次 | 核对结果 |
|---|---|---|
| 00:51 | 把输入 3 和 2 的最低位、高位分别送到权重 5 和 7，如何恢复十进制结果？ | 低位得到 5，高位得到 12。恢复位权后是 5 + 12 × 2 = 29。 |
| 02:12 | 能效变成 1.3 倍，同一任务的能量变化多少？ | 1 − 1/1.3 ≈ 23.08%。平均功率还取决于任务耗时。 |
| 03:37 | 二值输入和二值输出之间，哪一步决定归约是否为全数字？ | 看总和由数字计数或加法器保存，还是由连续的位线电压表示。 |
| 07:06 | 四位补码 1001 乘 3，按两位一组重编码会得到什么？ | 低组贡献 +3，高组贡献 −2 × 3 × 4，合计 −21。 |
| 11:33 | 频率上限从 1.36 提到 1.49 GHz，周期缩短多少？ | 1 − 1.36/1.49 ≈ 8.72%。静态时序分析给出的是时钟上限。 |
| 13:05 | 脉动能效和广播能效的比值会随输出列数怎样变化？ | 单列约 5.76，四列约 1.49，满载约 0.38。满载后额外传输不再带来填充空闲列的好处。 |
| 16:45 | 把二进制小数 0.011 截断为 0.01，相加结果差多少？ | 少了 2 的负三次方，即 0.125。直接截断和舍入可能得到不同答案。 |
| 20:32 | 权重 5 按位翻转后怎样修正？ | 八位补码取反得到 −6，加 1 得 −5。输入也取负，于是 (−3) × (−5) = 15。 |
| 25:19 | 若原逻辑占整块面积 11.415%，局部面积减少 68.97%，整块缩小多少？ | 其余部分固定时，整体减少约 7.87%。该算例是后布局评估，存储访问仍主导时序。 |

## 修改与复现

每章的镜头、画面标签、原文定位与旁白保存在 `lesson/`。主图由 `graphics.py`、`history_art.py`、`integer_art.py`、`data_art.py`、`float_art.py`、`design_art.py` 绘制。每句旁白对应一组原理图高亮状态。为了给推导和阅读留时间，成片采用逐步展开和静止停留，转场按 24 Hz 时间基准编码，使用可变帧率。

使用 Windows 微软雅黑和 Consolas 字体、Python 3.12、Pillow、NumPy、PyAV 19、sherpa-onnx 2.0.4，以及 FFmpeg 和 FFprobe。将 FFmpeg 工具目录加入 PATH 或设置 FFMPEG_DIR。普通话女声来自[开源 MeloTTS](https://github.com/myshell-ai/MeloTTS)，本地合成。将 [sherpa-onnx 打包模型](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-melo-tts-zh_en.tar.bz2) 解压到 `tmp/course/vits-melo-tts-zh_en`，也可以用 MELO_DIR 指定模型位置。模型与中间帧存放在本地。

从项目根目录依次运行下面的命令。缓存按读音生成，修改模型或发音参数后需要另设缓存版本。合成声音有细微随机变化，时长由音频重新计算。

```powershell
./.venv/Scripts/python.exe -X utf8 video/narrate.py
./.venv/Scripts/python.exe -X utf8 video/build.py 1 2 3 4 5 6 7 8 join
./.venv/Scripts/python.exe -X utf8 video/split.py
./.venv/Scripts/python.exe -X utf8 video/verify.py
```

成片、字幕、讲义和分章视频保存在 `output/video/`。校验程序解码成片，对照字幕与基准图像、检查音频和章节时点，并将场景总览及结果写入 `tmp/course/`。该检查不能判断每一个专业词的发音。
