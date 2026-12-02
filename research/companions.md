# JSSC扩展及关键VLSI/CICC补充文献

检索日期：2026-12-02；补充记录 37 条。

## 证据边界

除明确标记full_text_read的DIMCA和iMCU外，技术概述主要来自IEEE摘要、作者机构页面及正式会议program；逐页原文核对仍需结合下载台账。DOI、正式卷期与IEEE article number通过Crossref注册元数据复核。期刊early access年和正式卷期年分别记录。

## 跨文献比较方法

1. 将测量记录定义为 (架构、工艺、容量、输入位宽、权重位宽、输出/累加位宽、格式、V、f、温度、input toggle、输入/权重稀疏、精确/近似、统计边界)。缺任一关键条件时保留原值，不强行统一排名。
2. 先确认operation计数：一个MAC常被计为2OPS，但部分文章按1-bit乘/加计数。只有论文明确给出换算规则才从归一化TOPS/W/b反推原生精度。以DIMCA1为例，原生4b/1b约248TOPS/W，归一化1b/1b约990，二者不是四倍硬件改进。
3. 峰值能效与峰值吞吐通常在不同供电。TSMC3nm为0.5V最大能效、1.1V最大计算密度；2nm同理0.5V与1.2V。不得把各自峰值组合成单工作点。
4. TOPS/W至少拆成macro、accelerator、SoC与端到端(含外部存储/主机)。系统能量=宏运算+读写/更新+部分和/特征缓冲+互联+非线性+控制+外存；对每篇逐项标明纳入范围。
5. 稀疏指标同时保留dense与实际非零数量及元数据开销。OS-CIM20.9→137.2来自dense→2:16，不能单独用137.2与dense宏比。input toggle和zero sparsity也不是同一变量。
6. 整数固定点、BF16、FP16、FP32、POSIT和MX格式分别比较。浮点标签不能保证逐位IEEE等价：预对齐、指数共享、尾数截断、近似乘法和舍入顺序均可能改变数值。应同时给MAC误差、模型准确率/困惑度及重训需求。
7. 计算密度(TOPS/mm²)和权重密度(Kb/mm²)分开列。时分复用可以提高权重密度但降低吞吐；单独使用乘积FoM会掩盖应用的硬性吞吐约束。工艺节点也不宜用简单平方比例归一化代替真实版图结果。
8. Transformer必须区分prefill和decode：序列长度、batch、KV缓存、异常值比例与非线性占比决定有效能效。µJ/token只在相同模型和上述条件下可比较。
9. 将流片实测、宏实测+系统仿真、版图后仿真、纯架构模型四种证据单列；TCAD2024 MLPerf系统改进是基于实测宏特征的系统仿真，不是完整加速器芯片实测。

## 阅读路线

基础：Colonnade → TSMC全精度主线 → ReDCIM。近似：DIMCA → Multiply-Less → Mitchell/STAR-SRAM。系统：TranCIM → MulTCIM → TensorCIM → iMCU/S2D/OS-CIM。落地：Compiler → ETCIM → ASIL-D联合对齐。LLM：OA-CIM → LLM-CIM → D2CIM（区分prefill/decode）。

## 2021 | IEEE Journal of Solid-State Circuits | Colonnade: A Reconfigurable SRAM-Based Digital Bit-Serial Compute-In-Memory Macro for Processing Neural Networks

- DOI：[10.1109/JSSC.2021.3061508](https://doi.org/10.1109/JSSC.2021.3061508)；IEEE ID：9373949。
- 分类：整数/位串行/可重构。
- 指标：{"process_nm": 65, "capacity_kb": 16, "input_weight_bits": "1–16 / 1–16", "energy_efficiency": "117.3 TOPS/W @1b; 2.06 TOPS/W @16b"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：Colonnade 是理解数字位串行架构的基础。128×128 bitcell 阵列用数字运算保留可扩展精度，精度降低可减少运算周期；它展示位宽灵活性与数字精确运算的价值，但高位宽端的吞吐/能效成本必须纳入。
- 注意：117.3 与2.06分别属于1b和16b，不能把低位宽峰值移植到INT8。；容量以作者机构摘要128×128=16Kb为准；部分二手对比表写64Kb，未采用。
- 一手来源：[来源1](https://pure.kaist.ac.kr/en/publications/colonnade-a-reconfigurable-sram-based-digital-bit-serial-compute-/)
- 原文状态：pending；全文核对：False。

## 2023 | IEEE Journal of Solid-State Circuits | ReDCIM: Reconfigurable Digital Computing- In -Memory Processor With Unified FP/INT Pipeline for Cloud AI Acceleration

- DOI：[10.1109/JSSC.2022.3222059](https://doi.org/10.1109/JSSC.2022.3222059)；IEEE ID：9968289。
- 分类：浮点/统一 FP-INT/系统处理器。
- 指标：{"process_nm": 28, "format": "BF16 / INT8", "energy_efficiency": "29.2 TFLOPS/W BF16; 36.5 TOPS/W INT8"}
- 版本关系：作者明确标注 ISSCC 2022 扩展版；对应ISSCC29.2/IEEE9731762。
- 分析：ReDCIM 将指数预对齐、可重构阵列内累加和逐位 Booth 乘法组织为统一FP/INT流水线。意义在于把DCIM从低精度推理宏推进到兼顾高精度与格式灵活性的处理器。研究时应拆开预对齐误差、乘法跳过与流水线利用率的贡献。
- 注意：BF16标称支持不自动等于IEEE浮点逐位一致；需检查指数预对齐、截断及舍入。；论文定位云端应用；单芯片能效不能等同完整云端系统含外存能效。
- 一手来源：[来源1](https://pure.kaist.ac.kr/en/publications/redcim-reconfigurable-digital-computing-in-memory-processor-with-/)；[来源2](https://fengbintu.github.io/publications/)
- 原文状态：pending；全文核对：False。

## 2023 | IEEE Journal of Solid-State Circuits | TranCIM: Full-Digital Bitline-Transpose CIM-based Sparse Transformer Accelerator With Pipeline/Parallel Reconfigurable Modes

- DOI：[10.1109/JSSC.2022.3213542](https://doi.org/10.1109/JSSC.2022.3213542)；IEEE ID：9931922。
- 分类：Transformer/转置/可重构数据流。
- 指标：{"process_nm": 28, "reported_conference_energy": "15.59 µJ/token（ISSCC版题名指标，JSSC需复核）"}
- 版本关系：作者明确标注 ISSCC 2022 扩展；会议IEEE9731645。
- 分析：TranCIM 以全数字位线转置支持Transformer动态矩阵计算，并在流水与并行执行模式之间切换。相比仅提高宏峰值，它面向QK/AV等操作的数据布局和层间依赖，是研究注意力算子映射的重要主线。
- 注意：每token能量须固定模型、序列长度、batch、精度和是否含非线性算子。；不可直接把会议版题名数字视为期刊版所有配置下的结果。
- 一手来源：[来源1](https://fengbintu.github.io/publications/)；[来源2](https://ieeexplore.ieee.org/document/9931922/)
- 原文状态：pending；全文核对：False。

## 2024 | IEEE Journal of Solid-State Circuits | MulTCIM: Digital Computing-in-Memory-Based Multimodal Transformer Accelerator With Attention-Token-Bit Hybrid Sparsity

- DOI：[10.1109/JSSC.2023.3305663](https://doi.org/10.1109/JSSC.2023.3305663)；IEEE ID：10226612。
- 分类：Transformer/多模态/多级稀疏。
- 指标：{"process_nm": 28, "energy": "2.24 µJ/token on ViLBERT-base", "relative_energy": "2.50–5.91× lower than compared accelerators"}
- 版本关系：作者明确标注 ISSCC 2023 16.1 扩展；会议IEEE10067842。
- 分析：MulTCIM 联合利用attention、token与bit稀疏；长距离复用消除、运行时token剪枝、模态自适应网络和有效位宽平衡缓解不规则稀疏造成的阵列空闲。其核心贡献是让稀疏收益兑现到实际执行时间，适合分析稀疏调度的代价。
- 注意：token裁剪是算法与硬件共同优化，需同步报告精度变化。；2.24µJ/token对应ViLBERT-base；不能直接与自回归LLM解码每token比较。
- 一手来源：[来源1](https://researchportal.hkust.edu.hk/en/publications/multcim-digital-computing-in-memory-based-multimodal-transformer-/)；[来源2](https://fengbintu.github.io/publications/)
- 原文状态：pending；全文核对：False。

## 2025 | IEEE Journal of Solid-State Circuits | TensorCIM: Digital Computing-in-Memory Tensor Processor With Multichip-Module-Based Architecture for Beyond-NN Acceleration

- DOI：[10.1109/JSSC.2024.3406569](https://doi.org/10.1109/JSSC.2024.3406569)；IEEE ID：10555118。
- 分类：Beyond-NN/Gather/多芯粒/FP32。
- 指标：{"process_nm": 28, "conference_metrics": "3.7 nJ/Gather; 8.3 TFLOPS/W FP32（会议版，期刊逐项复核）"}
- 版本关系：作者明确标注 ISSCC 2023 16.4 扩展；会议IEEE10067285。
- 分析：TensorCIM 将CIM拓展到推荐与图神经网络中的gather/reduction等不规则访存。REGM消除重复gather和归约，EOCI平衡子阵列工作量，ILA-CIM前瞻输入以提高利用率。其价值是说明计算密集宏仍需配合访存管理才能处理内存受限算子。
- 注意：多芯粒结构中的链路、主机和外存是否计入能量必须确认。；这里的FP32和gather指标不能与整数矩阵乘法峰值混合排名。
- 一手来源：[来源1](https://computer-arch-dev.hkust.edu.hk/publication/jssc25-tensorcim/)；[来源2](https://researchportal.hkust.edu.hk/en/publications/tensorcim-digital-computing-in-memory-tensor-processor-with-multi/)
- 原文状态：pending；全文核对：False。

## 2024 | IEEE Journal of Solid-State Circuits | DIMCA: An Area-Efficient Digital In-Memory Computing Macro Featuring Approximate Arithmetic Hardware in 28 nm

- DOI：[10.1109/JSSC.2023.3313519](https://doi.org/10.1109/JSSC.2023.3313519)；IEEE ID：10266328。
- 分类：近似整数/近似压缩器/建模。
- 指标：{"process_nm": 28, "capacity_kb": "16Kb each", "macro_area_mm2": "DIMCA1 0.049; DIMCA2 0.033", "input_weight_bits": "DIMCA1 1–4 /1; DIMCA2 1/1", "energy_efficiency": "DIMCA2 2219TOPS/W @0.5V,1b/1b,25% input TR; DIMCA1 native248TOPS/W @0.5V,4b/1b; normalized≈990TOPS/W @1b/1b", "compute_density": "DIMCA2 607TOPS/mm² @1b/1b; DIMCA1 98TOPS/mm² @4b/1b", "accuracy": "CIFAR10: DIMCA1 90.41%; DIMCA2 86.96%", "measurement": "five-chip PPA distribution @0.9V; voltage0.5–1.1V, temperature sweep"}
- 版本关系：对应ISSCC2022 DIMC IEEE9731659；原文引用[37]并基于同系列prototype展开。
- 分析：DIMCA 以单重/双重近似压缩器减少累加逻辑面积，并用近似感知训练和MB-XNOR编码补偿确定性误差。数字电路避免模拟累加漂移，但这里主动采用近似运算，不能称无损。原文能量分解显示DIMCA1加法树与压缩器合计约81%，bitcell仅约1.2%，说明DCIM优化重点往往在逻辑而非存储节点。另建面积、吞吐、能效、NRMSE参数模型，给出近似级别/位宽/复用之间的取舍。
- 注意：2219是低位宽并有25%输入翻转率条件的宏峰值。；DIMCA1摘要990是1b/1b归一化值，TableII的4b/1b原生值为248。；文中设计空间外推属于校准模型预测，不能全部当实测。；高温泄漏升高会改变能效趋势；源表和实测曲线需同时阅读。
- 一手来源：[来源1](https://par.nsf.gov/servlets/purl/10526027)
- 原文状态：downloaded_public_repository；全文核对：True。

## 2024 | IEEE Journal of Solid-State Circuits | A 28-nm 64-kb 31.6-TFLOPS/W Digital-Domain Floating-Point-Computing-Unit and Double-Bit 6T-SRAM Computing-in-Memory Macro for Floating-Point CNNs

- DOI：[10.1109/JSSC.2024.3375359](https://doi.org/10.1109/JSSC.2024.3375359)；IEEE ID：10477933。
- 分类：浮点/BF16/数字6T宏。
- 指标：{"process_nm": 28, "capacity_kb": 64, "energy_efficiency": "31.6 TFLOPS/W（题名指标）"}
- 版本关系：与ISSCC2023 7.2 IEEE10067260题名和指标对应；属同系列期刊版，扩展范围待全文核对。
- 分析：该工作结合数字域浮点运算单元与double-bit 6T SRAM宏，是从整数DCIM迁移到浮点CNN的重要样本。与ReDCIM并读，可对照指数预处理、尾数乘加结构与存储组织的不同选择；应重点核实double-bit结构如何降低乘法与数据通路开销。
- 注意：目前题名/DOI与机构元数据确认；位宽详细格式、供电、稀疏率与误差要从全文核实。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/10477933/)
- 原文状态：pending；全文核对：False。

## 2025 | IEEE Journal of Solid-State Circuits | A Multiply-Less Approximate SRAM Compute-In-Memory Macro for Neural-Network Inference

- DOI：[10.1109/JSSC.2024.3433417](https://doi.org/10.1109/JSSC.2024.3433417)；IEEE ID：10622078。
- 分类：近似整数/无乘法网络/算法电路协同。
- 指标：{"process_nm": 28, "precision": "2-to-8b scalable approximate DCIM"}
- 版本关系：对应ISSCC2023 7.3 IEEE10067305同系列；作者资料确认期刊发表。
- 分析：利用multiply-less神经网络减少数字乘加电路的开销。研究价值是把原本在电路层寻找的面积收益转移到算子形式选择，适合与DIMCA近似压缩器比较误差来源；也必须考虑重训、模型替换与对任务泛化的代价。
- 注意：属于算法-电路共同近似，不能与无损INT8在同一精度标签下直接比。；会议题名38–102TOPS/W不能未经核查直接充当期刊版完整条件。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/10622078/)；[来源2](https://nics-aim.ee.tsinghua.edu.cn/research/publications)
- 原文状态：pending；全文核对：False。

## 2024 | IEEE Journal of Solid-State Circuits | iMCU: A 28-nm Digital In-Memory Computing-Based Microcontroller Unit for TinyML

- DOI：[10.1109/JSSC.2024.3362274](https://doi.org/10.1109/JSSC.2024.3362274)；IEEE ID：10436137。
- 分类：TinyML/数字宏+MCU/软硬件协同。
- 指标：{"process_nm": 28, "chip_area_mm2": 2.73, "end_to_end": "ResNetv1 102.18µJ/inference and60.9ms @0.7V", "accelerator": "8.86TOPS/W and29.4GOPS @0.6V", "MCU_energy_efficiency": "7.26TOPS/W @0.6V (OP_IMC /total MCU energy)", "accuracy": "ResNetv1 CIFAR10 86.96%; tiny-conv four-keyword GSCD91.34%", "measurement": "15 dies @0.7V; −15 to75°C; macro energy tested with50% sparsity"}
- 版本关系：CICC2023 iMCU IEEE10121221的JSSC展开；会议与期刊系统指标一致。
- 分析：iMCU 用较少的数字IMC硬件加速主要卷积/加法，权重主要存于高密度foundry SRAM，并以小块分组流水线协同scratchpad、DMA和主机。支持TFLite-micro/MLPerf-Tiny路径，展示了宏PPA以外的软件部署和存储组织问题。原文总能量中加速器约59%，未加速算子在加速后仍占约13%延迟。
- 注意：8.86为加速器能量分母，7.26为全MCU能量分母，但运算分子仍只统计OP_IMC，二者均须说明。；102.18µJ@0.7V与8.86TOPS/W@0.6V属于不同工作点。；p9正文出现MCU compute density4.11TOPS/mm²，与吞吐/面积及结论的层级不自洽，本报告不采用该项。；部分speedup数字来自SPIKE功能仿真；不能写成整芯片实测。
- 一手来源：[来源1](https://par.nsf.gov/servlets/purl/10526028)
- 原文状态：downloaded_public_repository；全文核对：True。

## 2026 | IEEE Journal of Solid-State Circuits | A 3 nm FinFET 125 TOPS/W-29 TFLOPS/W, 90 TOPS/mm 2 -17 TFLOPS/mm 2 SRAM-Based INT8, and FP16 Digital-CIM Compiler With Support for Multi-Weight Update/Cycle

- DOI：[10.1109/JSSC.2025.3646072](https://doi.org/10.1109/JSSC.2025.3646072)；IEEE ID：11316899。
- 分类：先进工艺/Compiler/精确浮点路径。
- 指标：{"process_nm": 3, "format": "INT8 / FP16", "energy_efficiency": "INT8 124.6TOPS/W @0.5V; FP16 28.6TFLOPS/W @0.5V", "area_efficiency": "INT8 90.2TOPS/mm² @1.1V; FP16 17.4TFLOPS/mm² @1.1V"}
- 版本关系：VLSI2025 C1-1/IEEE11074897对应扩展；不是ISSCC2024 INT12宏的同一题目。
- 分析：该compiler以leaf-cell拼接生成灵活宏配置，并用multiplication-first浮点流程提高算术精度。与早期定制单宏相比，主要进步是可集成的配置生成、格式支持和每周期多权重更新。它适合评估DCIM能否形成可复用IP，而不仅是测试芯片记录。
- 注意：最大能效在0.5V，最大面积效率在1.1V，不是同一同时成立工作点。；FP16与BF16、POSIT的尾数/指数精度和误差语义不同。；early access2025-12-29，正式卷期2026年61(4)，不可误标为2025卷期。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/11316899/)；[来源2](https://www.vlsisymposium.org/wp-content/uploads/VLSI2025_Advanceprogram0422.pdf)
- 原文状态：pending；全文核对：False。

## 2026 | IEEE Journal of Solid-State Circuits | ETCIM: Error-Tolerant Digital CIM Processor With Redundancy-Free Hard Error Repair and Run-Time Soft Error Correction

- DOI：[10.1109/JSSC.2025.3566283](https://doi.org/10.1109/JSSC.2025.3566283)；IEEE ID：11007640。
- 分类：可靠性/ECC/硬错误与软错误。
- 指标：{"format": "INT8", "energy_efficiency": "19.5TOPS/W with error correction", "circuit_gains": "hard repair up to8.47× power and18.16× area savings; cell correction latency up to96.8% lower"}
- 版本关系：作者明确标注VLSI2024扩展（IEEE10631443）；正式JSSC2026年61(2)。
- 分析：ETCIM指出数字计算路径准确仍不能消除SRAM单元硬错误和翻转。FACI/输入馈送适应故障分布，BW-ECC面向多权重块并纠正MAC错误，PCEC在计算时隐藏单元纠错延迟。这条路线把关注点从标称PPA推进到可制造性、成品率与运行可靠性。
- 注意：需核实错误注入模型、可纠错位数、覆盖率和ECC使能状态。；不能拿含ECC的19.5TOPS/W与未含可靠性开销的峰值宏作等口径结论。
- 一手来源：[来源1](https://repository.hkust.edu.hk/ir/Record/1783.1-170203)；[来源2](https://fengbintu.github.io/research/)
- 原文状态：pending；全文核对：False。

## 2026 | IEEE Journal of Solid-State Circuits | OS-CIM: A 28-nm Output-Stationary SRAM Compute-in-Memory Macro Featuring Dynamic Look-Ahead Zero Weight Skipping and Runtime Partial Sum Quantization

- DOI：[10.1109/JSSC.2026.3675444](https://doi.org/10.1109/JSSC.2026.3675444)；IEEE ID：11456066。
- 分类：数据流/Output-stationary/部分和本地化。
- 指标：{"process_nm": 28, "precision": "INT8", "energy_efficiency": "20.9 dense→137.2TOPS/W at2:16 weight sparsity;0.45V;ViT-Base", "relative": "1.29× macro EE;1.39× system EE vs compared DCIM"}
- 版本关系：CICC2025 IEEE10982878明确同系列扩展；作者chip gallery同时列出两版。
- 分析：OS-CIM用可单周期读写的定制8T单元存储部分和，让累加留在宏内，缓解传统WS中高精度部分和反复读写缓冲的能耗。动态前瞻零权重跳过适配OS数据流并缓解负载失衡，运行时部分和量化降低累加器成本。该工作说明最优驻留对象不一定是权重。
- 注意：137.2为2:16稀疏点；dense只有20.9，同一论文内部已相差6.56倍。；RPQ引入精度处理，须结合ViT任务精度结果，不宜泛称完全精确INT8 MAC。
- 一手来源：[来源1](https://xplorestaging.ieee.org/document/11456066)；[来源2](https://seo.ece.cornell.edu/chip-gallery/)
- 原文状态：pending；全文核对：False。

## 2026 | IEEE Journal of Solid-State Circuits | STAR-SRAM: 16-bit Floating-Point SRAM-Based Digital Computing-in-Memory Macro in a 28 nm

- DOI：[10.1109/JSSC.2026.3694927](https://doi.org/10.1109/JSSC.2026.3694927)；IEEE ID：11543489。
- 分类：浮点/BF16/近似乘法/联合PPA优化。
- 指标：{"process_nm": 28, "format": "BF16", "energy_efficiency": "up to43.06TFLOPS/W", "compute_density": "up to1.89TFLOPS/mm²", "weight_density": "400Kb/mm²"}
- 版本关系：与CICC2024 STAR-SRAM IEEE10529048同系列；JSSC2026年61(9)。
- 分析：STAR-SRAM以模型先确定宏参数，再结合预乘法对称对齐、近似乘法与稀疏门控，联合优化能效、计算密度和权重密度。它强调多目标FoM，能避免单纯堆高TOPS/W而牺牲存储密度。适合与TSMC multiplication-first精度路径及Mitchell近似宏并读。
- 注意：BF16格式并不意味着硬件乘法无近似。；三项up-to指标未证实同一V/f/数据点，不能直接相乘宣称同时达成FoM。
- 一手来源：[来源1](https://sscs.ieee.org/tag/sram/)；[来源2](https://ieeexplore.ieee.org/document/11543489/)
- 原文状态：pending；全文核对：False。

## 2026 | IEEE Journal of Solid-State Circuits | A 22-nm 109.3-to-249.5-TFLOPS/W Outlier-Aware Floating-Point SRAM Compute-in-Memory Macro for Large Language Models

- DOI：[10.1109/JSSC.2025.3571315](https://doi.org/10.1109/JSSC.2025.3571315)；IEEE ID：11016687。
- 分类：LLM/Outlier-aware/混合FP-INT。
- 指标：{"process_nm": 22, "format": "BF16 outliers +INT4 normal values", "energy_efficiency": "109.3–249.5TFLOPS/W（范围条件待原文）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：OA-CIM专门处理LLM异常值与普通值的逐元素混合精度。作者说明支持INT4+浮点MAC，数字兼容的LUT算术可避免把全部参数提高位宽。关键是联合优化异常值保留、指数处理和读出编码，而非只追求低位宽峰值。
- 注意：指标上下界对应的稀疏/数据格式/电压条件需全文核实。；作者news将格式写FP16，摘要描述BF16异常值，报告采用摘要描述并保留待全文核对。；正式卷期是JSSC2026年61(2)，2025是接收/early access年。
- 一手来源：[来源1](https://zhutmost.com/news)；[来源2](https://ieeexplore.ieee.org/document/11016687/)
- 原文状态：pending；全文核对：False。

## 2026 | IEEE Journal of Solid-State Circuits | A 28-nm 88.3-TFLOPS/W POSIT-Approximate-Calculation-Based Digital Computing-in-Memory Macro Incorporating Final-Cycle Fusion and Joint Skipping

- DOI：[10.1109/JSSC.2025.3590632](https://doi.org/10.1109/JSSC.2025.3590632)；IEEE ID：11113258。
- 分类：POSIT/近似数字宏。
- 指标：{"process_nm": 28, "format": "POSIT approximate", "energy_efficiency": "88.3TFLOPS/W（题名）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：该工作将POSIT格式的可变尾数精度与近似计算结合，并引入末周期融合和联合跳过。它说明新数制并非只换编码：可变字段解析、对齐及执行周期同样影响面积/能效。应比较相同误差约束下的POSIT与BF16，而不是只比标称位宽。
- 注意：作者与ISSCC2024 34.1的清华POSIT团队不同，未证实扩展关系，不应误连。；POSIT是独立数制，其TFLOPS计数和误差需说明。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/11113258/)
- 原文状态：pending；全文核对：False。

## 2024 | IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems | Efficient Processing of MLPerf Mobile Workloads Using Digital Compute-In-Memory Macros

- DOI：[10.1109/TCAD.2023.3333290](https://doi.org/10.1109/TCAD.2023.3333290)；IEEE ID：10318181。
- 分类：系统评估/MLPerf/宏到系统落差。
- 指标：{"macro_process_nm": 4, "evaluation": "accelerator simulation calibrated from fabricated4nm macro", "results": "macro utilization3.04×; EDP0.34× vs original configuration on MLPerf Mobile"}
- 版本关系：与TSMC ISSCC2023 4nm数字宏主线相接；属TCAD系统评估补充。
- 分析：基于4nm宏特征研究数据流、宏维度与多宏组合对MLPerf Mobile的影响。它是本综述比较方法的重要补充：宏峰值很好，实际网络仍可能因映射尺寸、内存访问和利用率而显著损失。其结果支持用端到端工作负载评估配置，而不直接推断芯片能效。
- 注意：文中系统改进来自加速器仿真，不能标成整系统流片测量。；3.04×和0.34×相对论文原始配置，不是跨产品绝对排名。
- 一手来源：[来源1](https://ieeexplore.ieee.org/abstract/document/10318181)
- 原文状态：pending；全文核对：False。

## 2022 | 2022 IEEE Symposium on VLSI Technology and Circuits (VLSI Technology and Circuits) | A 12nm 121-TOPS/W 41.6-TOPS/mm2 All Digital Full Precision SRAM-based Compute-in-Memory with Configurable Bit-width For AI Edge Applications

- DOI：[10.1109/VLSITechnologyandCir46769.2022.9830438](https://doi.org/10.1109/VLSITechnologyandCir46769.2022.9830438)；IEEE ID：9830438。
- 分类：整数/全精度/先进工艺。
- 指标：{"process_nm": 12, "energy_efficiency": "121TOPS/W", "compute_density": "41.6TOPS/mm²", "format": "configurable bit-width full precision"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：TSMC在12nm展示全数字全精度及可配置位宽，适合补齐22nm/5nm/4nm主线之间的结构对照。研究重点应从工艺优势分离位宽配置、累加器共享和宏密度的贡献。
- 注意：题名未给121对应位宽/V/f/翻转率，本记录不补猜。；需原文核对容量与4b/4b条件后才可归一化。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/9830438/)
- 原文状态：pending；全文核对：False。

## 2024 | 2024 IEEE Symposium on VLSI Technology and Circuits (VLSI Technology and Circuits) | A 28nm 4170-TFLOPS/W/b and 195-TFLOPS/mm2/b Multiply-Free Fully-Digital Floating-Point Compute-In-Memory Macro with Mitchell's Approximation

- DOI：[10.1109/VLSITechnologyandCir46783.2024.10631459](https://doi.org/10.1109/VLSITechnologyandCir46783.2024.10631459)；IEEE ID：10631459。
- 分类：浮点/无乘法/Mitchell近似。
- 指标：{"process_nm": 28, "format": "BF16", "energy_efficiency": "65.15TFLOPS/W BF16; title4170TFLOPS/W/b normalized", "compute_density": "title195TFLOPS/mm²/b; institution abstract rendered304TFLOPS/mm²(疑有小数点缺失，未采用)"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：通过Mitchell近似将浮点乘法转为位并行加法，配合优化FA/加法树/二补码单元和稀疏结果门控。它通过算法误差换取数字计算逻辑减少，适合与DIMCA和multiply-less网络区分近似发生在算子、位运算还是网络训练层。
- 注意：65.15→4170恰为约64倍，但/b具体归一化规则仍应查原文，不能假设通用乘全位宽。；机构摘要面积数出现304、题名归一化195，可能原生应为3.04；未在表中采用未经原文核实的猜值。
- 一手来源：[来源1](https://researchportal.hkust.edu.hk/en/publications/a-28nm-4170-tflopswb-and-195-tflopsmmsup2supb-multiply-free-fully-2/)
- 原文状态：pending；全文核对：False。

## 2024 | 2024 IEEE Custom Integrated Circuits Conference (CICC) | STAR-SRAM: 43.06-TFLOPS/W, 1.89-TFLOPS/mm 2 , 400-Kb/mm 2 Floating-Point SRAM-Based Digital Computing-in-Memory Macro in 28-nm CMOS

- DOI：[10.1109/CICC60959.2024.10529048](https://doi.org/10.1109/CICC60959.2024.10529048)；IEEE ID：10529048。
- 分类：浮点/BF16/数字宏。
- 指标：{"process_nm": 28, "energy_efficiency": "43.06TFLOPS/W", "compute_density": "1.89TFLOPS/mm²", "weight_density": "400Kb/mm²"}
- 版本关系：后续JSSC2026 IEEE11543489。
- 分析：STAR-SRAM会议版是28nm BF16数字宏的重要基准；建议与2026期刊版作为同一研究族保留两份原文，详细实现与误差分析优先阅读期刊。
- 注意：不要将会议与期刊版统计为两次独立架构突破。；近似运算与供电条件从期刊和会议原文一起核对。
- 一手来源：[来源1](https://www.ieee-cicc.org/wp-content/uploads/2024/04/CICC-2024-Program-4-20-24.pdf)
- 原文状态：pending；全文核对：False。

## 2023 | 2023 IEEE Custom Integrated Circuits Conference (CICC) | iMCU: A 102-μJ, 61-ms Digital In-Memory Computing-based Microcontroller Unit for Edge TinyML

- DOI：[10.1109/CICC57935.2023.10121221](https://doi.org/10.1109/CICC57935.2023.10121221)；IEEE ID：10121221。
- 分类：TinyML/数字宏+MCU。
- 指标：{"process_nm": 28, "energy_latency": "102µJ,61ms（题名）"}
- 版本关系：后续JSSC2024 IEEE10436137。
- 分析：iMCU会议版以完整推理能量和延迟呈现系统收益，值得作为宏到产品化部署的实例；JSSC版提供更完整的软件框架、微架构与多芯片测试细节。
- 注意：必须说明模型及供电，端到端能量不能与macro TOPS/W互换。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/10121221/)
- 原文状态：pending；全文核对：False。

## 2025 | 2025 IEEE Custom Integrated Circuits Conference (CICC) | A 28nm 20.9-137.2 TOPS/W Output-Stationary SRAM Compute-in-Memory Macro Featuring Dynamic Look-ahead Zero Weight Skipping and Runtime Partial Sum Quantization

- DOI：[10.1109/CICC63670.2025.10982878](https://doi.org/10.1109/CICC63670.2025.10982878)；IEEE ID：10982878。
- 分类：数据流/Output-stationary/部分和本地化。
- 指标：{"process_nm": 28, "energy_efficiency": "20.9–137.2TOPS/W"}
- 版本关系：后续JSSC2026 IEEE11456066。
- 分析：OS-CIM会议版把部分和放在宏内存储累加；与JSSC2026联合阅读，可观察论文从宏结构到稀疏调度和系统评估的展开。
- 注意：范围上限来自稀疏配置；条件参见期刊版记录。
- 一手来源：[来源1](https://ieeexplore.ieee.org/document/10982878/)
- 原文状态：pending；全文核对：False。

## 2025 | 2025 IEEE Custom Integrated Circuits Conference (CICC) | Pro-Cache-CIM: A 28nm 69.4TOPS/W Product-Cache-based Digital-Compute-in-Memory Macro Leveraging Data Locality Pattern in Vision AI Tasks

- DOI：[10.1109/CICC63670.2025.10983358](https://doi.org/10.1109/CICC63670.2025.10983358)；IEEE ID：10983358。
- 分类：LUT/Product-cache/视觉局部性。
- 指标：{"process_nm": 28, "energy_efficiency": "69.4TOPS/W（题名）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：Pro-Cache-CIM把视觉任务中反复出现的数据局部性转化为乘积复用，减少重复计算。对LUT数字CIM而言，预计算本身是否值得取决于复用次数；因此应计入cache填充、替换和命中率，分析跨模型/跨层收益。
- 注意：数据局部性依赖任务，不能把题名峰值当随机输入下普遍能效。；完整测量供电、位宽、cache开销需原文核实。
- 一手来源：[来源1](https://www.ieee-cicc.org/wp-content/uploads/2025/04/CICC-2025-Program-4-8-25.pdf)；[来源2](https://nics-aim.ee.tsinghua.edu.cn/research/publications)
- 原文状态：pending；全文核对：False。

## 2025 | 2025 IEEE Custom Integrated Circuits Conference (CICC) | A 52.03TOPS/W DCIM-Based Accelerator with FlashAttention and Sparsity-Aware Alignment for LLMs

- DOI：[10.1109/CICC63670.2025.10982870](https://doi.org/10.1109/CICC63670.2025.10982870)；IEEE ID：10982870。
- 分类：LLM/FlashAttention/稀疏对齐。
- 指标：{"energy_efficiency": "52.03TOPS/W（题名）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：将FlashAttention与稀疏感知对齐集成到DCIM加速器，针对注意力中间矩阵、数据转置和稀疏不规则性的系统开销。需检验softmax、KV更新与非矩阵算子是否在端到端能量中，以避免把算法减少访存与宏PPA混为一项。
- 注意：题名叫LLM，但应逐项确认测试模型、序列长度与prefill/decode；仅凭题名不能推断大模型整模型演示。
- 一手来源：[来源1](https://www.ieee-cicc.org/wp-content/uploads/2025/04/CICC-2025-Program-4-8-25.pdf)
- 原文状态：pending；全文核对：False。

## 2024 | IEEE Solid-State Circuits Letters | S2D-CIM: SRAM-Based Systolic Digital Compute-in-Memory Framework With Domino Data Path Supporting Flexible Vector Operation and 2-D Weight Update

- DOI：[10.1109/LSSC.2024.3463697](https://doi.org/10.1109/LSSC.2024.3463697)；IEEE ID：10684274。
- 分类：脉动/混合数据流/二维权重更新。
- 指标：{"process_nm": 22, "precision": "8b input,8b weight,21b output", "energy_efficiency": "systolic9.19;broadcast24.4TOPS/W", "write_bandwidth": "1.187Tb/s"}
- 版本关系：CICC2024 S2D-CIM IEEE10529046的SSCL主题论文。
- 分析：S2D-CIM用domino数据通路、可配置异步时序和二维burst写入适应向量级运算。它牺牲部分广播峰值以获得更灵活映射，再用脉动/广播混合模式提高任务有效能效。新意在于把权重更新也视为CIM的第一类成本。
- 注意：9.19与24.4为不同数据流模式；较低峰值可对应更高实际利用率。；写带宽是阵列内接口能力，不等同芯片外部持续带宽。
- 一手来源：[来源1](https://ieeexplore.ieee.org/abstract/document/10684274)；[来源2](https://ir.pku.edu.cn/handle/20.500.11897/725092)
- 原文状态：pending；全文核对：False。

## 2024 | VLSI | ETCIM: An Error-Tolerant Digital-CIM Processor with Redundancy-Free Repair and Run-Time MAC and Cell Error Correction

- DOI：[10.1109/VLSITechnologyandCir46783.2024.10631443](https://doi.org/10.1109/VLSITechnologyandCir46783.2024.10631443)；IEEE ID：10631443。
- 分类：可靠性/ECC。
- 指标：{"journal": "JSSC2026 IEEE11007640"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：VLSI2024可靠性原型，是ETCIM期刊版的会议源头。
- 注意：作者明确标注VLSI扩展关系。
- 一手来源：[来源1](https://researchportal.hkust.edu.hk/en/publications/etcim-an-error-tolerant-digital-cim-processor-with-redundancy-fre-2/)
- 原文状态：pending；全文核对：False。

## 2025 | VLSI | A 3nm 125 TOPS/W-29 TFLOPS/W, 90 TOPS/mm2-17 TFLOPS/mm2 SRAM-Based INT8 and FP16 Digital-CIM Compiler with Multi-Weight Update/Cycle

- DOI：[10.23919/VLSITechnologyandCir65189.2025.11074897](https://doi.org/10.23919/VLSITechnologyandCir65189.2025.11074897)；IEEE ID：11074897。
- 分类：先进工艺/Compiler。
- 指标：{"process_nm": 3, "energy_efficiency": "124.6TOPS/W INT8,28.6TFLOPS/W FP16@0.5V", "compute_density": "90.2TOPS/mm² INT8,17.4TFLOPS/mm² FP16@1.1V"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：TSMC数字CIM compiler会议源头，支持leaf-cell拼接、多权重更新及INT8/FP16。
- 注意：后续JSSC2026 IEEE11316899；最大能效与最大面积效率属于不同供电。
- 一手来源：[来源1](https://www.vlsisymposium.org/wp-content/uploads/VLSI2025_Advanceprogram0422.pdf)
- 原文状态：pending；全文核对：False。

## 2025 | VLSI | LLM-CIM: A 28nm 126.7TOPS/W Input-LUT-Based Digital CIM Macro with Reconfigurable Matrix Multiplication and Nonlinear Operation Modes for LLMs

- DOI：[10.23919/VLSITechnologyandCir65189.2025.11074939](https://doi.org/10.23919/VLSITechnologyandCir65189.2025.11074939)；IEEE ID：11074939。
- 分类：LLM/Input-LUT/非线性重构。
- 指标：{"process_nm": 28, "energy_efficiency": "126.7TOPS/W onLLaMA2-7B", "resource_utilization": "95.6–98.7%"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：以共享输入LUT提高复用，异常值重排平衡INT8/INT4位宽，再将矩阵和非线性计算资源重构匹配。它把DCIM从只做GEMM推进到全算子资源分配，是研究LLM端到端瓶颈的关键补充。
- 注意：峰值能效与利用率都依赖映射和任务配置；片上完整模型存储范围要看原文。
- 一手来源：[来源1](https://xplorestaging.ieee.org/document/11074939)
- 原文状态：pending；全文核对：False。

## 2026 | VLSI | A 2nm 234.4 TOPS/W and 511.9 TOPS/mm2 Digital Computing-in-Memory Compiler with Multiple MAC Units per Weight and Multiple Data Format Support

- DOI：[10.1109/VLSITechnologyandCir65830.2026.11577204](https://doi.org/10.1109/VLSITechnologyandCir65830.2026.11577204)；IEEE ID：11577204。
- 分类：先进工艺/Compiler/权重复用。
- 指标：{"process_nm": 2, "Vmin": "<0.38V", "energy_efficiency": "234.4TOPS/W@0.5V", "compute_density": "511.9TOPS/mm²@1.2V"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：每个权重配多个MAC单元，配合多格式和多宏配置，进一步提高利用率和吞吐。研究时应将2nm工艺、权重复用度和外围复制的贡献分开。
- 注意：不同供电峰值不能同时相乘；位宽与翻转率需全文核实。
- 一手来源：[来源1](https://archive.vlsisymposium.org/26web/wp-content/uploads/2026/05/VLSI26_Program_Finalv2.pdf)
- 原文状态：pending；全文核对：False。

## 2026 | VLSI | A 28nm 44.15TFLOPS/W and 1.57TFLOPS/mm2 Joint-Alignment Floating-Point CIM Macro with ISO26262 ASIL-D Safety Level for Autonomous Driving

- DOI：[10.1109/VLSITechnologyandCir65830.2026.11577409](https://doi.org/10.1109/VLSITechnologyandCir65830.2026.11577409)；IEEE ID：11577409。
- 分类：可靠性/浮点/联合对齐。
- 指标：{"process_nm": 28, "energy_efficiency": "44.15TFLOPS/W", "compute_density": "1.57TFLOPS/mm²", "fault_coverage": "99.50%（论文指标）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：指数-尾数联合对齐复用无效位减少截断，混合加法树共享XOR，统一解码器保护最终MAC结果。说明误差精度和故障覆盖可联合设计。
- 注意：ASIL-D表述为论文报告的设计/故障覆盖水平，不能直接当完整汽车产品认证；需复核故障模型。
- 一手来源：[来源1](https://archive.vlsisymposium.org/26web/wp-content/uploads/2026/05/VLSI26_Program_Finalv2.pdf)
- 原文状态：pending；全文核对：False。

## 2026 | VLSI | A 40nm 24.85-to-80.59 TFLOPS/W FP8 Computing-in-Memory Macro with Outlier-Aware Hierarchical-Alignment for Edge Transformers

- DOI：[10.1109/VLSITechnologyandCir65830.2026.11577503](https://doi.org/10.1109/VLSITechnologyandCir65830.2026.11577503)；IEEE ID：11577503。
- 分类：浮点/FP8/异常值分级对齐。
- 指标：{"process_nm": 40, "format": "FP8", "energy_efficiency": "24.85–80.59TFLOPS/W"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：双指数分级对齐分离异常值，sign-magnitude串行流水对齐和拼接型反号加法树减少对齐/累加成本。适合与OA-CIM比较异常值在格式、对齐和电路层的处理。
- 注意：能效范围和任务准确率仍需原文条件；不能与BF16按同浮点精度直接排名。
- 一手来源：[来源1](https://archive.vlsisymposium.org/26web/wp-content/uploads/2026/05/VLSI26_Program_Finalv2.pdf)
- 原文状态：pending；全文核对：False。

## 2026 | CICC | D2CIM: A 28nm 53.3 TFLOPS/W Decoding Digital CIM Macro for Efficient FlashMLA-based LLM Inference

- DOI：[10.1109/CICC65509.2026.11509467](https://doi.org/10.1109/CICC65509.2026.11509467)；IEEE ID：11509467。
- 分类：LLM/解码/FlashMLA/FP8。
- 指标：{"process_nm": 28, "energy_efficiency": "up to53.3TFLOPS/W", "comparison": "1.93–2.79× decoding EE improvement;2.57× latency improvement onDeepSeekV3 evaluation"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：针对逐token解码中的权重/KV不易长期驻留、低利用率和对齐冲突，结合AT-ACC MAC、免转置FP8对齐与FlashAttention数据流。它把prefill优化与decode优化明确区分，是最新重要补充。
- 注意：模型评估不等于完整DeepSeekV3模型全部装入28nm芯片；实测宏与系统外推边界需全文核实。
- 一手来源：[来源1](https://researchportal.hkust.edu.hk/en/publications/dsup2supcim-a-28nm-533-tflopsw-decoding-digital-cim-macro-for-eff/)
- 原文状态：pending；全文核对：False。

## 2026 | CICC | TOKCIM: A 65nm All-Digital Compute-in-Memory Transformer Accelerator with Advanced Weight Sparsity Handling and SoftMax Acceleration

- DOI：[10.1109/CICC65509.2026.11509500](https://doi.org/10.1109/CICC65509.2026.11509500)；IEEE ID：11509500。
- 分类：Transformer/稀疏/Softmax。
- 指标：{"process_nm": 65}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：把全零初始化、分组剪枝与Softmax筛选相结合，改善权重载入和计算成本。作为成熟工艺的系统对照有价值，应把算法裁剪与硬件改进分离。
- 注意：当前一手来源只确认题目、作者和会议；5.73TOPS/W等二手摘要数字未纳入主比较，待原文。
- 一手来源：[来源1](https://hongwujiang.github.io/)
- 原文状态：pending；全文核对：False。

## 2024 | CICC | S2D-CIM: A 22nm 128Kb Systolic Digital Compute-in-Memory Macro with Domino Data Path for Flexible Vector Operation and 2-D Weight Update in Edge AI Applications

- DOI：[10.1109/CICC60959.2024.10529046](https://doi.org/10.1109/CICC60959.2024.10529046)；IEEE ID：10529046。
- 分类：脉动/二维更新。
- 指标：{"process_nm": 22, "capacity_kb": 128}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：向量级脉动输入提高模型映射灵活性，二维burst复用数据通路减少更新代价。与SSCL版作为一族保存。
- 注意：SSCL2024 IEEE10684274给出更完整模式能效条件。
- 一手来源：[来源1](https://ic.pku.edu.cn/kxyj/kydt/8e779a76169c4495b0e801d4ad2c025c.htm)
- 原文状态：pending；全文核对：False。

## 2024 | CICC | Quartet: A 22nm 0.09mJ/Inference Digital Compute-in-Memory Versatile AI Accelerator with Heterogeneous Tensor Engines and Off-Chip-Less Dataflow

- DOI：[10.1109/CICC60959.2024.10529063](https://doi.org/10.1109/CICC60959.2024.10529063)；IEEE ID：10529063。
- 分类：系统/四象限异构/动态图。
- 指标：{"process_nm": 22, "energy": "0.09mJ/inference onGCN-PubMed"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：按照矩阵稀疏性与动态性划分四种张量引擎，并以统一存储池/多发射提高利用率。说明DCIM的通用性来自数据流和异构资源而非单宏无限适配。
- 注意：0.09mJ对应GCN-PubMed，不适用于所有AI模型；off-chip-less须限定模型与工作集。
- 一手来源：[来源1](https://ic.pku.edu.cn/kxyj/kydt/8e779a76169c4495b0e801d4ad2c025c.htm)
- 原文状态：pending；全文核对：False。

## 2024 | CICC | A 1-TFLOPS/W, 28-nm Deep Neural Network Accelerator Featuring Online Compression and Decompression and BF16 Digital In-Memory-Computing Hardware

- DOI：[10.1109/CICC60959.2024.10529079](https://doi.org/10.1109/CICC60959.2024.10529079)；IEEE ID：10529079。
- 分类：系统/BF16/在线压缩。
- 指标：{"process_nm": 28, "format": "BF16", "energy_efficiency": "1TFLOPS/W（题名，系统级待原文确认）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：把在线压缩/解压与BF16数字IMC结合，补齐单宏能效和完整DNN资源的差距。重点是解压吞吐、模型压缩率和中间特征流量。
- 注意：题名1TFLOPS/W需核实统计边界和模型，不与STAR43.06宏级数值混比。
- 一手来源：[来源1](https://www.engineering.columbia.edu/sites/default/files/2025-09/mingooseok.pdf)
- 原文状态：pending；全文核对：False。

## 2024 | CICC | A 28nm 128TFLOPS/W Computing-In-Memory Engine Supporting One-Shot Floating-Point NN Inference and On-Device Fine-Tuning for Edge AI

- DOI：[10.1109/CICC60959.2024.10528985](https://doi.org/10.1109/CICC60959.2024.10528985)；IEEE ID：10528985。
- 分类：浮点/One-shot/片上微调。
- 指标：{"process_nm": 28, "format": "BF16", "energy_efficiency": "128TFLOPS/W（会议原始题名）"}
- 版本关系：独立补充；未确认ISSCC扩展关系。
- 分析：无乘法卷积核与输入-权重联合对齐共同实现单周期浮点计算，再加入片上微调。适合对照通用精确BF16与近似专用网络之间的取舍。
- 注意：后续JSSC2025 IEEE10829928；完整微调范围、模型改变及误差从原文核实。
- 一手来源：[来源1](https://ieeexplore.ieee.org/abstract/document/10528985)
- 原文状态：pending；全文核对：False。

## 2025 | IEEE Journal of Solid-State Circuits | A Computing-in-Memory Engine Supporting One-Shot Floating-Point NN Inference and On-Device Fine-Tuning for Edge AI

- DOI：[10.1109/JSSC.2024.3522304](https://doi.org/10.1109/JSSC.2024.3522304)；IEEE ID：10829928。
- 分类：浮点/One-shot/片上微调。
- 指标：{"process_nm": 28, "format": "BF16", "conference_metrics": "128TFLOPS/W;7.02TOPS/mm²（北大官方CICC2024介绍，期刊待复核）"}
- 版本关系：作者简历确认JSSC论文；与CICC2024 one-shot FP128引擎同系列，待原文引用明确扩展范围。
- 分析：用无乘法卷积核定制单周期浮点计算，并联合输入-权重对齐降低移位复杂度，配合轻量片上微调。它是浮点无乘法/可训练DCIM的重要支线，需要把模型算子变化与电路效率分开理解。
- 注意：原始模型是否必须替换/重训、片上微调范围和精度损失应阅读全文。；不等同通用BF16乘法器无损执行任意预训练模型。
- 一手来源：[来源1](https://ic.pku.edu.cn/kxyj/kydt/8e779a76169c4495b0e801d4ad2c025c.htm)；[来源2](https://haikangdiao.github.io/)
- 原文状态：pending；全文核对：False。

## 易混边界与排除项

- A Floating-Point 6T SRAM In-Memory-Compute Macro Using Hybrid-Domain Structure for Advanced AI Edge Chips：Hybrid-domain，非纯数字；对应ISSCC2023 7.1，宜单独边界对照。
- A 16nm 96Kb Integer/Floating-Point Dual-Mode-Gain-Cell-Computing-in-Memory Macro (ISSCC2024 34.2)：Gain-cell动态存储而非SRAM；不能列入SRAM DCIM核心统计。
- An Area-Efficient Lookup-Table-Based eDRAM Digital CIM Macro for Neural Network Inference：虽digital，但eDRAM存储，单列技术边界。
- A 22-nm Delta–Sigma Computing-In-Memory SRAM Macro With Near-Zero-Mean Outputs and LSB-First ADCs：ADC/模拟累加体系，不因数字接口或SRAM存储而归为DCIM。
- 68.22 TOPS/W Full Boolean Logic Supportable eDRAM-Based Digital CIM (CICC2026)：eDRAM数字CIM，非SRAM。
- A 0.0257mm² 1.16µW KWS SoC with Hybrid Cap-ROM-IMC/SRAM-NMC (VLSI2026 C8.2)：ROM模拟IMC+SRAM近存混合系统，非SRAM DCIM宏。
- 3D Digital Compute-in-Memory Benchmark with A5 CFET Technology：TCAD/NeuroSim预测，不是流片实测；如补充，只放仿真展望。
