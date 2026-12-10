# SRAM 数字存算的早期起点与范围：1992—2019 年的可核实证据

本章的结论是：广义 SRAM 数字存算至少在 1992 年已有公开原始论文和工作的 SRAM 原型；2017 年已有面向缓存的布尔计算架构，2019 年已有支持多位整数、浮点指令的数字位串行 SRAM 硅片。因此，不能把 2020 年笼统写成 SRAM 数字存算或多位数字算术的诞生年。较晚的紧耦合、多比特并行 MAC 宏有自己的创新边界，应准确说明其计算粒度、阵列位置、吞吐和面积口径。

这是“本轮可确认的早期公开证据”，不是穷尽检索后证明的绝对首次。本章没有证明 1992 年之前不存在同类设计，也没有把回顾文献、网站上传目录或 PDF 生成时间当成首发日期。

本轮建立 9 个节点，实际读完其中 6 个节点的技术与测量正文，并核对关键原图；本地证据为 7 个 PDF 文件或目标论文摘录、共 47 页。1999 年 C-RAM 是 1992 年同族的补充证据；Khwa 2018 仅保存目标论文 3 页摘录，没有归档整本会议。2016 可配置 SRAM、2018 Neural Cache、2019 Duality Cache 仍是明确的摘要或元数据级灰色节点，不计作已读全文或定量演进主链。所有记录单列于 `research/evolution/early_origins_evidence.json`，不改变原有 73 条主库。

## 1. 先定义“数字”，再安排时间线

“存的是数字”“最终输出数字”“使用 CMOS 数字工艺”和“多项乘积在数字域精确归约”是四个不同事实。SRAM 位单元本来保存二进制状态，但多行同时导通之后，可以采用不同计算方式：

1. 列旁布尔 ALU 从感测后的位值执行真值表，用寄存器保存进位，逐位完成算术。这属于数字 SRAM 近阵列 SIMD 的早期路线。
2. 位线实现 AND、NOR 等布尔关系，外围补充 XOR、条件写回与进位。必须继续检查它只支持布尔操作，还是能执行普通整数加乘。
3. 多个单元的电流或电压先叠加，再以参考电压、时间阈值或量化器判断结果。这属于模拟或混合感测路径；即使输入、权重和输出都是一位，也不能据此改写为数字加法树。
4. 数字乘积生成、位权处理和加法归约在阵列周边或阵列间构成并行多比特 MAC。它与前三类存在继承关系，但不是同一粒度的硬件结构。

同样，AND 后用 XOR 归约得到的无进位多项式乘法，不是普通整数乘法。布尔计算能力不能自动提升为 INT8 MAC；浮点由成千条位串行操作完成，也不能写成一拍浮点 FMA。

## 2. 可核实的时间索引

| 时间与版本 | 机制与范围 | 本轮证据层级 | 可以使用的 PPA 证据 |
|---|---|---|---|
| 1992-05，CICC C-RAM；1999 期刊补证 | SRAM 列旁真值表 ALU、位串行 SIMD | 两份作者原稿全文与原型图已读 | 8 Kbit SRAM 原型读—算—写 114 ns；PE 占总面积 9% |
| 2014-05，ICASSP Compute Memory | SRAM PWM 输入、位线模拟量、SAD 与最小值搜索 | 作者原稿全文与能量图已读；模拟边界 | 模型估计能量降低 63%，不进数字 MAC 主链 |
| 2015-06 会议／2016-02 在线期刊，可配置 SRAM/CAM | push-rule 6T 搜索与布尔逻辑 | 官方会议 program、作者原稿首页；未读完整 PDF | CAM 阵列面积、search/bit 指标，仅灰色索引 |
| 2017-02，HPCA Compute Caches | 位线布尔计算、缓存局部性与控制扩展 | 完整技术正文及原图已读 | 指定应用建模加速 1.9×、能量减少因子 2.4× |
| 2017-12，X-SRAM v1 预印本 | 8T／8+T 读口、布尔感测、read-compute-store | 指定 v1 全文及电路表已读；感测边界 | 45 nm PTM SPICE 的 fJ/bit 与 ns，无硅测 MAC 增益 |
| 2018-02，ISSCC Khwa 二值 AI 宏 | split-WL SRAM，电压归约与参考感测 | 原始论文完整正文、Fig31.5.1–7 已读；模拟边界 | 2.3 ns winner detection；55.8 TOPS/W 有特别 OP 定义 |
| 2018-05，Neural Cache v1；后有 ISCA 正式版 | 缓存转置布局、位串行 NN 算术 | 作者预印本摘要及可索引技术片段；完整 PDF 未取得 | 摘要系统结果单列，不进入全文核验的增益主链 |
| 2019-02-19，ISSCC Compute SRAM | 8T 转置、数字进位、predication、整数及序列化 FP | 3 页作者原稿及 Fig14.2.1–7 已读 | 8b 加法 122 GOPS、乘法 9.4 GOPS，28 nm 硅测 |
| 2019-06-22，ISCA Duality Cache | 缓存内 SIMT、FP／超越函数、编译支持 | 作者机构摘要和出版元数据；未读完整 PDF | 摘要 benchmark 结果只作索引，面积分母待核 |

这里的日期分别是会议月份、实际报告日期、期刊首发或预印本 v1 日期，不能把不同日期类型拼成精确的“某天发明”。X-SRAM 的 2017 v1 与 2018 修订／期刊版必须分别标记；Neural Cache 的 2019 Micro 版本和后来的 retrospective 也不能替代 2018 原稿。

## 3. 1992 C-RAM：位串行数字处理器放到 SRAM 列旁

Elliott、Snelgrove 与 Stumm 的 C-RAM 将很小的处理单元按存储阵列的列间距放在感测放大器旁。全局控制器广播操作码，每个 PE 从本列取数据；三输入 ALU 以 8:1 多路选择器实现任意三输入布尔真值表，X、Y 和写使能状态支持条件执行。一次操作按读、运算、写回三个阶段完成，多列同时处理不同向量元素。它减少了数据经过窄外部总线往返的次数，已经具备“把位并行度留在存储内部”的核心思想。[E1992，原稿 p2–3/Figs3–5；[作者原文](https://www.eecg.toronto.edu/~stumm/Papers/Elliott-CICC92.pdf)]

原型是 1.2 μm CMOS 的 8 Kbit、6T SRAM，64 个 PE 各对应 128 bit。论文报告 114 ns 读—算—写周期；64 个列译码器中有一个出错，其余功能工作。PE 占芯片总面积约 9%，这是总面积份额，不等于相对裸 SRAM 的面积增加恰好 9%。原型还没有移位寄存器，不能把后续增强 PE 的能力全部倒写回这一片硅。[E1992，p2/Prototype、p3/Figs4–5]

其代价也很具体：宽整数的一次加法被拆成多次位操作，向量各元素必须按 PE 访问方向布置；低并行度任务可能浪费列。1999 年同族文章进一步解释了 corner-turning 数据布局，以及 88T／147T PE 的取舍：增加寄存器与相邻 PE 分组可以减少访存次数、支持位并行分组，但会增加列旁逻辑面积。[E1992 的 1999 补证，p4–6/Figs6–7；[作者期刊原文](https://www.eecg.toronto.edu/~stumm/Papers/Elliott-IEEEDTC99.pdf)]

必须剥离论文中的另一条 DRAM 规划。1992 年的 4 Mbit DRAM 设计仍在进行；32 MB、128K PE、150 ns 周期的系统吞吐是预测，不是前述 8 Kbit SRAM 原型的实测。1999 Table2 与 Sun Sparc 的巨大 benchmark 加速也采用大规模 DRAM 系统模拟，不能移到 SRAM 宏演进图上。1999 回顾表列出更早的 C-RAM 年份，仅能作为进一步查证的指针；本轮没有取得对应年份同期公开原文，不据此提前“已证首发”。

## 4. 2015—2017：从 SRAM/CAM 布尔计算到缓存架构

Jeloka 等人的 2015 VLSI 前版，官方 program 已确认 28 nm push-rule 6T 的可配置 TCAM/BCAM/SRAM。2016 JSSC 题名进一步明确 logic-in-memory。本轮只有 program 和作者 PDF 首页索引，因此将完整稳定性、逻辑模式和版图的细节保留为待核。program 的 64×64 BCAM、370 MHz@1 V、0.6 fJ/search/bit 是搜索指标；2–5× 阵列面积差异的对照是专用 CAM 单元，不是完整 MAC 宏。[E2016，2015 前版官方 program p22/session19-4；[官方议程](https://archive.vlsisymposium.org/15web/pdf/VLSI2015_Circ_program_v3.pdf)、[期刊 DOI](https://doi.org/10.1109/JSSC.2016.2515510)]

2017 Compute Caches 将这类位线布尔操作带到处理器缓存层次。多个操作数只有位于合适的同一位线／分区时，才能用双行感测直接计算；因此创新同时涉及数据页偏移、block partition、cache controller、一致性、LSQ 与 ECC，而不只是增加一个感测门。论文的 clmul 通过 AND 与 XOR 实现无进位乘法，其运算域不同于带进位的整数乘加。[E2017_CC，p3/Fig2/TableI、p4–8/架构与软件；[机构托管原稿](https://www.cs.cmu.edu/~15740-f20/papers/hpca17-aga-computecache.pdf)]

在 SniperSim 的 8 核、2.66 GHz、32-byte SIMD 基线上，作者给出指定应用平均 1.9× 性能提升，以及基于 McPAT 与电路模型的 2.4× 能量减少因子。2.4× 的含义是约用原来的 1/2.4 能量，即约减少 58.3%，不是任意任务功耗直接减小 2.4 倍。另一组 4 KB 数据全在 L3、完美 operand locality 的微基准，得到 54× 吞吐和 9× 动态能量减少，这组条件明显强于应用平均值，不能替代前者。[E2017_CC，p9–11/§VI、Figs7–9]

电路估计给出 512×512 bit 子阵列面积增加 8%；64 B 的 AND/OR/XOR 操作却需要普通单次 read 的 3× 时间，其他相关操作为 2×。总体收益来自一次操作处理的数据量和数据搬移减少，不意味着每个底层存储访问都更快。原文引用的前作硅测与稳定性仿真，也不等于这套完整缓存处理器已经流片。[E2017_CC，p3、p9/§VI-C]

## 5. X-SRAM 与二值 AI 宏：为什么要按计算域核对原图

X-SRAM 的 2017 v1 以隔离读写的 8T、差分 8+T 等结构实现布尔功能，并讨论读两个源行、计算、写第三行的 read-compute-store。它非常适合作为位单元、写回路径与读扰动之间取舍的教材。但是若干方案用位线放电时序、voltage-divider 电平或非对称感测器判别逻辑结果，不能因为目标函数是 NAND/XOR，就宣称内部每一步都属于普通全摆幅数字逻辑。[E2017_XSRAM，v1 p3–6/Figs3–6；[指定 v1](https://arxiv.org/pdf/1712.05096v1)]

v1 的 TableI 是 45 nm PTM SPICE：8T skew sensing 为 3 ns、17.25 fJ/bit，8T voltage-divider 为 1 ns、11.22 fJ/bit，8+T differential 为 1 ns、29.67 fJ/bit；附录 6T 为 3 ns、29.3 fJ/bit。不同方案功能、稳健性和感测条件不同，未给同口径完整 MAC 基线，故这里只保留绝对模拟值。2018 修订增加作者、关联正式期刊，不能把后版作者和结果混进本次实际读的三作者 v1。[E2017_XSRAM，p4/仿真条件、p7/TableI、p8–10/附录]

Khwa 2018 则必须从严格数字 MAC 主线排除：原文明确由 VBL 电压承载多个输入×权重之和，再用参考电压判定二值结果或胜者。其 2.3 ns 是 VDD=1 V 的末层 winner detection，两个 FC 层合计 4.8 ns；61.4% 电流减少来自 MNIST 仿真。Fig31.5.7 的 73.4 pJ／层、55.8 TOPS/W 采用“一个 multiply-count 为一个 operation”，按 4096/73.4 pJ 可复算；若乘与 count 分开计，作者给 111.6 TOPS/W。能量表没有单独写明电压，不强行绑定时延工作点。[E2018_Khwa，源 PDF p15–17/Figs31.5.1–7；[原始论文内容的实际公开托管来源](https://reconfigdeeplearning.wordpress.com/wp-content/uploads/2018/02/isscc2018-31_digest.pdf#page=15)]

2014 Compute Memory 是另一个清楚的边界对照：二进制加权 PWM 字线驱动、位线电压、比较器和开关电容计算 SAD，并非数字 MAC。其对标准 SRAM 加外部数字 SAD 的 63% 能量降低为模型估计，Fig5 明确标为 Estimated。它能解释 SRAM IMC 为什么很早出现多种方向，却不能证明相同时期已有等精度的数字乘加宏。[E2014，p2–4/Figs2、4–5；[作者原稿](https://shanbhag.ece.illinois.edu/publications/Mingu-ICASSP2014.pdf)]

## 6. 2018—2019：从位串行 NN 映射到可编程硅片

Neural Cache 的作者预印本 v1 于 2018-05-09 公开，提出位串行缓存算术及神经网络映射，是连接布尔缓存与后续可编程算术的有用节点。但本轮正常作者源与 arXiv 恢复请求没有得到完整、可解析 PDF；部分下载以 `.pdf.partial` 保存，绝不计作原文精读。因此，本章只确认题名、作者摘要和技术方向，其系统加速数据留在灰色记录，不以未核批量、软件和能量条件的摘要结果构成跨代增益。[E2018_NeuralCache；[作者预印本记录](https://arxiv.org/abs/1805.03718)]

2019 ISSCC Compute SRAM 提供了更强的实物证据。8T transposable bitcell 保留横向 WL、纵向 BL 的普通读写，同时增加横向 compute BL 与纵向 compute WL。两个操作数的同位在位线上形成布尔结果，列末逻辑结合 carry latch 产生本位和与下一位进位，再写回；tag latch 对行执行条件 copy/add，使乘法可以逐位累加部分积。这里的 hybrid in-/near-memory 指逻辑的位置分工，不能翻译成模拟／数字混合乘加。[E2019_CRAM，PDF p1、p2/Figs14.2.1–3；[作者原稿](https://blaauw.engin.umich.edu/wp-content/uploads/sites/342/2019/04/14.2-A-Compute-SRAM-with-Bit-Serial-Integer_Floating-Point-Operations-for-Programmable-In-Memory-Vector-Acceleration.pdf)]

28 nm 样片含 Cortex-M0 和 8×16 KB CRAM、合计 128 KB、2048 个并行计算行。1.1 V、475 MHz 下，8b 加法 122 GOPS，8b 乘法 9.4 GOPS。最佳能效在另一工作点 0.6 V、114 MHz：加法 5.27 TOPS/W，乘法正文 0.56 TOPS/W、比较表 0.55 TOPS/W，保留此微小源内差异。[E2019_CRAM，p1、p2/Figs14.2.3–4、14.2.6]

下面是可复算的教学核对，目的仅是说明吞吐口径，不声称复现硬件：假定 2048 行每 cycle 都有效并行，8 位相加用 8 个 cycle，则吞吐为 2048×475 MHz/8=121.6 G additions/s，与报告的 122 GOPS 相符。32 位相加则是 30.4 G additions/s。位宽增长使每个元素变慢，行并行度又使整块阵列仍有较高吞吐；两者必须一起看。

浮点由重复整数加减乘除与 predication 组成。Fig14.2.3 给出 32 位 FP 加减 4978 cycle、0.20 GFLOPS，乘法 679 cycle、1.43 GFLOPS，除法 697 cycle、1.40 GFLOPS。用 2048×475 MHz/4978≈0.195 GFLOPS 也能复核其数量级。这里证明了数字 SRAM 的可编程 FP 操作能力，但不证明一拍 FP MAC、融合舍入、完整 IEEE 特殊值或异常语义。[E2019_CRAM，p1、p2/Fig14.2.3]

面积必须保留分母。列末逻辑使 SRAM bank／array 面积增加 4.5%；这不是整芯片只增加 4.5%。Fig14.2.6 的 32.7 GOPS 与 27.3 GOPS/mm² 采用 8b×8b Multiply and Add Operation 归一化，并且密度脚注明确只用 SRAM 面积。该表列 die 2.7 mm²，Fig14.2.7 则给 1.5×1.7 mm² 尺寸，二者不完全一致；不能擅自合并，也不能用整芯片面积重算后继续冠以作者原密度。

应用实测还给出对同芯片 M0 普通存储执行的 7.24× 卷积、35.1× FC、32.3× FIR、114× 图遍历加速。卷积是 Cuda-convnet 首层，FC 才是 AlexNet 末层。卷积输入和输出搬移分别占 46.2%、45.0%，计算只占 8.7%；图遍历计算占 99%。这正说明靠近数据能够带来多少收益，要结合工作负载和接口，而不能把一个最高任务倍数写成 SRAM 位单元的普适增益。[E2019_CRAM，p2/Fig14.2.5]

Duality Cache 随后把 SIMT、FP、超越函数和编译支持带到缓存内计算。作者机构记录足以确认 2019-06-22 正式出版及方向，但本轮 ACM 正常 PDF 请求被拒绝，尚未核完整基线、面积分母及评估方法。故其摘要的性能／能量倍数不接入定量主链，也不把实验室网页的粗略 January 日期当作正式首发。[E2019_DualityCache；[作者机构记录](https://keio.elsevierpure.com/en/publications/duality-cache-for-data-parallel-acceleration/)]

## 7. 怎样把前史接到后续 MAC 演进图

可以确认的机制传承是：列旁数字 PE 与全局 SIMD，发展为共享位线的布尔操作，再配合进位／条件写回和转置布局形成可编程多位算术。后续专用 DCIM MAC 宏进一步改变乘积并行度、位权处理和归约结构。这里描述的是可对照的技术路线，没有声称每篇后作都直接由前作派生；直接继承关系仍需作者引用或结构证据。

早期 PPA 不能串成一条跨年代倍率链。114 ns 是一次早期 SRAM 读—算—写，1.9× 是缓存架构应用加速，55.8 TOPS/W 含特定二值算子计数，122 GOPS 是 8b 加法，1.43 GFLOPS 是序列化 32 位浮点乘法，分母和操作都不同。只有固定算子、精度、活跃行数、周期、功耗边界、面积边界和 baseline，才允许给出“这一步提升多少”；没有合适基线就写 NR。

DRAM 还须单独隔离。SIMDRAM 的标题和作者摘要已明确采用 DRAM，最早预印本又在 2020 年末，不能因为它也采用 bit-serial SIMD，就被并入本章 SRAM 起点。1999 参考文献中的 1970 年 logic-in-memory 则只是历史线索；本轮未读该原文器件与电路，不据标题补造“1970 SRAM DCIM 宏”。

本章保留的空缺集中在三个明确节点：2016 可配置 SRAM/CAM 的完整期刊电路原图、Neural Cache 2018 的完整原始评估、Duality Cache 2019 的完整方法。它们都已记录原始链接、失败类型与证据层级，当前结论不依赖把这些空缺冒充已核实全文。
