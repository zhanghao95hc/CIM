# SRAM Digital Compute-in-Memory 文献库

以 **2020—2026 年 ISSCC 的 SRAM 数字存内计算（DCIM）论文**为主线，补充对应 JSSC 扩展版及关键 VLSI / CICC 论文。主库检索截止日期：2026-12-02；独立技术演进专题补充早期及2026公开原文，更新至2026-12-10。

当前正在进行全文下载、分类、逐篇分析和指标核对。检索记录不等于已取得全文；以文献台账中的下载状态和证据等级为准。

## 阅读入口

**SRAM DCIM 技术演进图谱（1992 至 2026 年）**

- [A3 横版一页图](output/pdf/SRAM_DCIM_技术演进一页图.pdf)把 34 个技术节点和五条分支放在同一张时间轴上，适合快速浏览或打印。
- [离线交互路线图](reports/evolution/atlas/SRAM_DCIM_交互路线图.html)为 34 项技术提供同步演示。选中节点，点击「播放」或「下一步」即可对照数据路径、算式和中间值。支持暂停、回退、变速与放大。11 项按教学周期推进，其余按原理步骤展示。可按技术分支、年份和指标筛选，切换五组对照条件并导出 CSV。在 GitHub 上请下载 HTML 后用浏览器打开。跳转原报告页码需保留项目目录结构。
- [88 页可编辑演示文稿](reports/evolution/atlas/SRAM_DCIM_演进与PPA.pptx)保留 20 页技术路线与定量对比。放映时点击第 3、4 页的技术名称，可跳转至对应的原理与算例页，再翻一页可看两种方案的对照图。图中的模块、连线和标注均可编辑。[生成与核对说明](scripts/atlas/README.md)

**完整研究与课程**

- [SRAM DCIM 技术演进公开课](video/README.md)共 8 章，约 27 分钟，配有普通话旁白和中文字幕。[完整视频](output/video/SRAM_DCIM_技术演进公开课.mp4) · [分章视频](output/video/分章视频/) · [时间索引与讲义](output/video/章节与讲义.md) · [字幕](output/video/SRAM_DCIM_技术演进公开课.srt)
- [SRAM数字存算一体技术路线演进与PPA研究](reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md)：从可核1992年SRAM原型到2026年，逐节点解释机制、收益、代价与比较基线；附[38页PDF](reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.pdf)及[可复算PPA台账](research/evolution/ppa_comparisons.csv)。
- [SRAM DCIM MACRO专项总结与详细分析](reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.md)：专门分析宏级位单元、整数/浮点通路、精度、复用/端口、时序与可靠性；附代表宏证据表和可复算教学模型。[PDF版](reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.pdf)。
- [可检索分类目录](reports/分类目录.html)：按年份、分类和全文状态筛选。
- [技术综述](reports/技术综述_2020-2026.md)：演进路线、关键取舍和可执行研究方向。
- [技术原理与评估方法](reports/技术原理与评估方法.md)：逐步解释二进制乘加、精确累加、端口时序、稀疏调度和系统评估。
- [计算通路与保护机制图解](reports/计算通路与保护机制图解.md)：先对齐/先乘法，以及表示、输出和存储保护的原创示意图。
- [可重构整数宏与动态逻辑机制分析](reports/可重构整数宏与动态逻辑机制分析.md)：Colonnade编码、动态节点、周期与估算脚注。
- [权重表示与复用数据流机制分析](reports/权重表示与复用数据流机制分析.md)：4b符号分片、SNN时间步分块、乘积cache和二维写入。
- [浮点数值路径深度分析](reports/浮点数值路径深度分析.md)：指数对齐、尾数保留位宽、符号补偿、误差及格式语义。
- [异常值与近似浮点宏机制分析](reports/异常值与近似浮点宏机制分析.md)：STAR-SRAM对称对齐、近似乘法、稀疏门控和工作点。
- [原文复核与关键技术详解](reports/原文复核与关键技术详解.md)：原文案例、计算域修正、测量脚注和可复现实验。
- [可靠性与稀疏调度深度分析](reports/可靠性与稀疏调度深度分析.md)：硬错误翻转补偿、MAC纠错、渐进故障定位与MulTCIM稀疏调度。
- [第三轮原版复核与机制补充](reports/第三轮原版复核与机制补充.md)：ETCIM真实码字、MulTCIM逐拍位权和完整表格复算。
- [Transformer预填充与解码机制分析](reports/Transformer预填充与解码机制分析.md)：TranCIM与LLM-CIM的层覆盖、外存边界和非线性路径。
- [D2CIM解码路径与缩放机制分析](reports/D2CIM解码路径与缩放机制分析.md)：双方向FP8缩放、OD-SFU与prefill/decode加权能量。
- [张量映射与多芯片系统分析](reports/张量映射与多芯片系统分析.md)：TensorCIM的gather、张量代数、四芯粒模块及互连瓶颈。
- [近似电路与自动化设计的证据边界](reports/近似电路与自动化设计的证据边界.md)：OpenACM方法原文、数值精度、面积分母与实现证据。
- [系统级仿真与数据搬移模型分析](reports/系统级仿真与数据搬移模型分析.md)：gem5宏模型、CPU/PSUM开销、能量标定与外推边界。
- [第四轮体系结构对比与复现模型](reports/第四轮体系结构对比与复现模型.md)：流量、周期、能量账本及跨算子比较。
- [第四轮先进工艺与结果级保护分析](reports/第四轮先进工艺与结果级保护分析.md)：2nm双MAC与RSW、联合对齐及残数保护的范围。
- [第四轮浮点训练与近似计算分析](reports/第四轮浮点训练与近似计算分析.md)：OA-CIM、L1/min one-shot与POSIT近似。
- [第四轮转置训练与POSIT数值路径分析](reports/第四轮转置训练与POSIT数值路径分析.md)：accurate模式契约、格式转换与主机参与训练。
- [第四轮输出驻留与可编程数据流分析](reports/第四轮输出驻留与可编程数据流分析.md)：OS-CIM、Vecim与Quartet的真实状态和访存边界。
- [第四轮共享指数与位级压缩分析](reports/第四轮共享指数与位级压缩分析.md)：TCL位权、FP8分层对齐和TOKCIM稀疏SoftMax。
- [第四轮扩散模型与动态带宽分析](reports/第四轮扩散模型与动态带宽分析.md)：MTDiff与Denim的内存、相似性与质量取舍。
- [第四轮可编程系统与数据搬移分析](reports/第四轮可编程系统与数据搬移分析.md)：iMCU及在线压缩/BF16加速器的系统分母。
- [第四轮浮点会议原版与乘法近似复核](reports/第四轮浮点会议原版与乘法近似复核.md)：逐版本核对浮点宏、Mitchell与Multiply-Less的原生指标和近似约束。
- [第四轮微缩格式与先进工艺原版复核](reports/第四轮微缩格式与先进工艺原版复核.md)：MXFP、ASR、可综合18A及3nm编译器的原始图表与数据流。
- [第四轮早期宏与非MAC应用原版分析](reports/第四轮早期宏与非MAC应用原版分析.md)：早期全数字宏，以及CIM-Spin、VIP-Sat和NeuroPilot的算法状态与评价单位。
- [逐篇文献分析](reports/逐篇文献分析.md)：架构、指标条件、技术评析、未知项和来源。
- [补充文献与指标可比性](reports/补充文献与指标可比性.md)：会议 / 期刊关系及原文指标核对。
- [全文下载台账](reports/全文下载台账.md)：已下载文件和待补全文。
- [文献范围与排除清单](reports/文献范围与排除清单.md)：检索边界和容易误收的论文。
- [BibTeX](reports/references.bib) 与 [结构化总台账](reports/文献总台账.json)。

本地合订 PDF：[原文深化技术报告·第四轮深化版](output/pdf/SRAM_DCIM_2020-2026_原文深化技术报告_第四轮深化版.pdf)，附可点击目录和章节书签。下载、原文阅读、原图核对分别留有证据；检索集合不宣称穷尽该领域全部论文。

状态更新2026-12-03：主目录73条，已归档并阅读72篇PDF，共428页（65篇IEEE会话原版、7篇公开作者/机构来源）；19篇另有IEEE HTML阅读历史，两种阅读证据按篇去重。第四轮新增归档49篇、249页：48篇IEEE原版（43篇工具明确成功、5篇超时后经本地身份核验恢复）和1篇NSF公开原稿，49篇均已完成技术与测量正文阅读及关键原图核对。另有3篇OpenACM/gem5方法作者稿独立列示、均已读，不混入主库或独立流片数量。

唯一尚缺的是[TCAD/MLPerf Mobile论文10318181](https://ieeexplore.ieee.org/document/10318181/)：本次已登录会员会话明确无该篇PDF访问；用户确认暂无机构订阅，先完成已有原文。该篇保持未取得全文，不由摘要补写实现。Git忽略原始全文，克隆仓库不会自动恢复本地PDF；所有文件路径和阅读定位见下载台账及逐篇记录。

浏览器工具超时不一定意味着文件未保存。继续下载前先检查本任务相关的本地下载文件，并以DOI/IEEE元数据、题名、PDF头、页数和SHA-256核验后归档；恢复文件保留原路径及来源，不虚称新下载，也不覆盖已有不同哈希的原版。

## 整理原则

- 区分精确整数、近似数字、浮点 / POSIT / 微缩格式、数据流与系统应用。
- 单列锁存器 / 标准单元式 DCIM；模拟、混合域、eDRAM、ReRAM 等列为边界或对照文献。
- 标明会议版与期刊扩展版关系，避免重复统计同一芯片成果。
- 保留输入 / 权重 / 输出位宽、供电、频率、稀疏度、输入翻转率、运算计数方式及宏 / 芯片测量边界；不直接按标题中的峰值排名。
- 区分 IEEE 正式原版、作者公开全文、演示讲稿、官方会议材料和仅有元数据的记录。

## 目录

| 路径 | 内容 |
| --- | --- |
| `library/` | 本地论文全文，按年份与技术类别归档 |
| `reports/` | 中文技术综述、逐篇分析、可浏览目录及下载缺口 |
| `research/` | 检索记录、结构化元数据、版本映射和来源证据 |
| `scripts/` | 目录构建、文献校验和报告生成脚本 |

原始 PDF、全文提取文本、浏览器下载文件和运行环境由 `.gitignore` 排除。Git 主要保存索引、分析、来源链接和可复现脚本。

## 技术路线演进与PPA专题

2026-12-10更新，独立合订38页。研究从本次原文可核的1992年6T-SRAM C-RAM原型出发，按首次公开时间追踪可编程算术、专用整数MAC、局部电路/时序优化、驻留与复用、浮点表示、低压保护及宏生成。34个已核实机制节点与7个边界或待核实节点分别列示；机制节点不等于独立论文或流片芯片数量。

每一步说明瓶颈、具体改动、PPA结果与代价。统一台账含203条比较、绝对值或NR记录，其中126组前后数值独立复算。面积、功率、频率、吞吐、能效分别保留分母、工作条件、原文页图和证据属性；跨工艺及精度数据不拼接成总体提升倍数。

- [合订源稿](reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md)与[证据JSON](research/evolution/evolution_evidence.json)、[CSV](research/evolution/ppa_comparisons.csv)。
- [原文来源清单](research/evolution/evolution_source_manifest.json)与[数值整合校验](research/evolution/evidence_validation.json)：原PDF路径、SHA、页数和逐项复算；来源URL格式检查不冒充所有链接在线可达检查。
- [3张原创可编辑SVG](reports/evolution/figures/)：早期能力演进、并行分支和局部/整体PPA分母。
- [报告校验](research/evolution/evolution_report_validation.json)与[PDF视觉复核](research/evolution/evolution_pdf_visual_review.json)：对应最终文件SHA及实际查看范围。

新增历史原文及2026公开作者稿作为补充集合，不静默改写原73条主库。2015/2016等未取得全文的线索单列；2018模拟电压归约宏不接入纯数字MAC定量主线。2026 AFPM仅为后布局实现，SLICE预印本的算术不一致保留待核，不据此宣称已核PPA提升。原始论文及全文提取文本仍不提交Git。

```powershell
& .\.venv\Scripts\python.exe -X utf8 scripts/build_evolution_figures.py
& .\.venv\Scripts\python.exe -X utf8 scripts/build_evolution_evidence.py
& .\.venv\Scripts\python.exe -X utf8 scripts/build_evolution_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/render_evolution_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/validate_evolution_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/review_evolution_pdf.py --high-pages 1,2
```

PDF内容改变后需重新渲染并实际查看，更新同SHA视觉记录，再运行 `scripts/validate_evolution_report.py --require-review`。克隆仓库不含被忽略的原文PDF；需按来源清单恢复原文后才能完整复核原文哈希。

## SRAM DCIM MACRO专题

宏层专题是独立综合，不把系统应用综述重新当成宏的性能排名。六个章节分别讨论范围与结构、位单元与整数数据通路、浮点与数值精度、阵列映射与复用、评估时序与可靠性、设计方法与结论。内容区分精确整数MAC、浮点对齐/截断、近似乘法及L1/min替代算子；将输入、权重、PSUM、更新端口和控制开销放回明确的宏边界。

2026-12-03版为65页，引用42条原文记录并补充1份既有官方POSIT标准；宏证据矩阵选取22个代表家族、保留30个对应版本。正文有3张原创机制图，独立脚本保存9组教学模型，矩阵另附12项位宽、周期、量纲与故障例子的复算。两类复算均不冒充原芯片复现。

- [结构化宏证据矩阵](research/macro/macro_evidence_matrix.json)与[CSV](research/macro/macro_evidence_matrix.csv)：同族版本关联，每个工作点绑定电压/频率/活动、证据性质、测量范围及原文页图；未知项保留null。
- [来源清单](research/macro/macro_source_manifest.json)：本专题引用的原文版本、SHA与模块源稿哈希。
- [教学复算记录](research/macro/macro_calculation_review.json)：有符号位串行、位片、II、双缓冲、容量/活动、稀疏、cache服务和单位换算；不冒充原RTL或样片复现。
- [最终校验记录](research/macro/macro_validation.json)及[PDF视觉复核](research/macro/macro_pdf_visual_review.json)：文件身份、链接、目录、嵌入字体与明确的视觉检查范围。

本专题PDF为本项目原创综合，单独纳入Git；原始论文全文仍被忽略。三张原创机制图同时保留可编辑SVG源文件。重新生成宏层专题可运行：

```powershell
& .\.venv\Scripts\python.exe -X utf8 scripts/macro_calculations.py
& .\.venv\Scripts\python.exe -X utf8 scripts/build_macro_figures.py
& .\.venv\Scripts\python.exe -X utf8 scripts/build_macro_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/render_macro_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/validate_macro_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/review_macro_pdf.py --high-pages 1,2
```

PDF内容改动后需重新渲染并实际查看页面，更新视觉记录，再运行 `scripts/validate_macro_report.py --require-visual`。该检查不会把旧SHA的视觉核验转移给新PDF。

## 全文校验

每篇成功归档的 PDF 应记录来源 URL、文件大小、页数及 SHA-256。HTML 登录页或错误页不能记为成功下载。讲稿与 press kit 不能记为论文原文。

## 重建与检查

使用安装了 `pypdf`、`reportlab`、`fonttools` 的 Python；PDF 合订脚本使用 Windows 宋体，并嵌入 Arial、Segoe UI Symbol 补充数学符号。此电脑已建立本地 `.venv`，生成时可使用 `.venv/Scripts/python.exe -X utf8`；环境本身不提交Git。Poppler用于版面渲染与核查。

```powershell
& .\.venv\Scripts\python.exe -X utf8 scripts/build_explanatory_figures.py
& .\.venv\Scripts\python.exe -X utf8 scripts/build_library.py
& .\.venv\Scripts\python.exe -X utf8 scripts/render_report.py
& .\.venv\Scripts\python.exe -X utf8 scripts/validate_library.py
& .\.venv\Scripts\python.exe -X utf8 scripts/check_report_layout.py
& .\.venv\Scripts\python.exe -X utf8 scripts/round4_architecture_model.py
```

`build_library.py` 合并人工核验的记录并保留来源，不会自动补猜缺失值。原文下载仍通过用户已授权的 IEEE 会话或明确公开的作者 / 机构来源取得。

检查浏览器延迟保存的原文可运行：

```powershell
& .\.venv\Scripts\python.exe -X utf8 scripts/recover_ieee_browser_downloads.py --download-dir D:\Download --dry-run
```

恢复脚本仅检查本地文件；核对候选后去掉 `--dry-run` 才会归档。仅有 DOI 和题名的文件保留为待确认候选，不能自动标为 IEEE 正式版；脚本保留下载原件及不同哈希的已有文件。

## Git

本地仓库使用 `main` 分支，`origin` 连接到 [zhanghao95hc/CIM](https://github.com/zhanghao95hc/CIM)。
