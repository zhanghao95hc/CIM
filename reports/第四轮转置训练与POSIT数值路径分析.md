# 第四轮转置训练与POSIT数值路径分析

本章新增两篇IEEE正式原文精读：PD-CIM期刊版10873364（14页，JSSC 2025，2981–2994）与双模式转置宏11475654（13页，JSSC 2026，5098–5110）。均已阅读全文、渲染全部页面并实际核对关键原图；取得文件、正式版身份、SHA及逐图定位保存在`research/round4_floating_reading_notes.json`。PD-CIM取得记录沿用root的`round4_ieee_downloads.json`，转置期刊版新增至`round4_floating_downloads.json`。会议HTML与本次期刊PDF分开记账，同一技术的会议/期刊不能重复算独立芯片。[PD-CIM正式原文](https://ieeexplore.ieee.org/document/10873364/)、[双模式转置正式原文](https://ieeexplore.ieee.org/document/11475654/)。

## 1. PD-CIM的收益来自有条件等价优化

PD-CIM与前章11113258的POSIT近似宏应分开理解。后者明确根据结果尾数长度舍弃部分积，再用共同周期控制继续近似；PD-CIM的主要机制是简化regime处理、利用空存储格预计算，以及在没有进位冲突时用OR替代加法。它没有把全部低位加法无条件改成OR。这里可称“数据通路中的等价优化”，不能扩大成已证明完整Posit Standard算术、quire、特殊值与所有舍入规则均被实现。[PD-CIM，PDF p3–9/Fig4–13](https://ieeexplore.ieee.org/document/10873364/)。

第一项BRPU利用regime连续0或1的thermometer编码。原本需要解码两个regime、相加，再编码为新的连续bit串；BRPU只解码绝对值较小的一方，对另一方做相应位移并用OR拼接。为什么要选较小者？同号相加时，大移位意味着更多活动；异号相加时，如果用过大的反向位移，原bit串可能移出有效区间，需要额外宽度才能避免错误。小绝对值解码、大绝对值移位同时约束了能耗和边界。原文中的局部面积−67.8%、功耗−79.6%属于相应regime电路对照，不能直接称整机节能同样比例。[PDF p4–6/Fig5–7](https://ieeexplore.ieee.org/document/10873364/)。

第二项CPCS把不够整齐的尾数长度转化为存储机会。固定4位unit放3位权重时剩一格，CPCS在装载时计算后续双bit运算中代价较高的critical bit并存入该格；运算时可在一周期处理两个相隔两位的激活bit。4位权重若LSB为0，可以等价视作左移一位的3位数，再借同一行2位权重unit的空格存critical bit；若LSB为1则回退普通bit-serial。POSIT16通过3位优先分段增加这种机会，例如将9位尾数分为100X、111X、011X，而不是两个满4位单元加一个零碎单元。[PDF p6–7/Fig8–10](https://ieeexplore.ieee.org/document/10873364/)。

这项机制也有训练含义：critical bit、单元关联和分段均依赖权重内容，权重更新后必须同步保持一致。作者指出加载/更新逻辑只在这些阶段工作，所评工作中98.7%的cycle用于计算；这一摊销条件不保证在所有更新频率下成立。不能把“预计算”写成训练期间永不重算的常量。

第三项CASU的精确条件可用整数式表达：当参与选择的数据字满足A&B=0时，没有某个位同时为1，于是A+B=A|B。对少量重叠位置，CASU检测是否真的同时为1；有冲突则回退ADD，并循环改变bit-serial执行顺序，让更多周期的有效位错开。它改变计算次序与资源选择，仍保留需要的加法。与之相反，转置宏近似模式的LOA主动忽略低位进位，允许数值误差；两者都出现OR门，契约完全不同。[PDF p8–9/Fig11–13](https://ieeexplore.ieee.org/document/10873364/)。

## 2. POSIT分格式、分分母报告，转换逻辑不是免费接口

该期刊支持参数化POSIT(8,1)、(8,2)、(16,2)、(16,3)。host先分析activation、weight和gradient分布，再选格式；片上FP-to-POSIT encoder在装载时转换数据，POSIT-to-FP decoder把计算结果送回常规FP系统。它没有给出一套完全自动的模型校准协议，也没有完整报告四格式各自的校准样本预算、参数搜索和转换PPA矩阵。因此“支持四格式”不能变成“四格式峰值相同”，也不能认为任意输入分布都已验证。[PDF p3/III、p10/Fig16](https://ieeexplore.ieee.org/document/10873364/)。

| 指标 | 正式期刊记录 | 解释边界 |
|---|---|---|
| 容量与面积 | 16 KB CIM、28 KB global buffer、1.41mm² | 不能把28 KB缓冲全部算作CIM尾数阵列 |
| P(8,1)峰值 | 宏83.23、片上system55.60 TFLOPS/W | 0.65V、260MHz、50%输入稀疏；期刊工作点不同于会议记录 |
| P(16,2)峰值 | 宏38.37、片上system27.61 TFLOPS/W | 不可套用P8的83.23 |
| 最大吞吐 | P8 3.86、P16 1.91 T OP/s | 1.0V、419MHz，与最高能效不同工作点 |
| 转换开销 | Codec占面积16.28%、功耗15.47% | 这是芯片breakdown，未单独给每元素转码能量和周期 |

Fig14的高分辨率表和脚注明确给出0.65V/260MHz/50% input sparsity。此前会议10454567的工作点应继续按会议自身证据报告，不能把新期刊数值回填成会议原图内容。Fig15另给global buffer面积12.38%、功耗13.35%，说明从宏扩大到片上system，转换与缓冲会改变分母；再扩大到host或DRAM还要继续补齐访问成本。[PDF p9/Fig14–15、p12/Table III](https://ieeexplore.ieee.org/document/10873364/)。

Table I在0.65V/260MHz下给出三个工作负载：ResNet18/ImageNet训练采用P(16,2)，表内准确率69.7%、相对FP32损失0.04个百分点，宏16.27/system10.45 TFLOPS/W；GPT-2/Wikitext-2推理采用P(8,1)，PPL21.31，宏34.30/system21.79；ViT-B/ImageNet推理同样P(8,1)，准确率80.17%、损失0.14个百分点，宏33.81/system21.48。system脚注包括片上组件但排除片外数据访问。这些任务结果不能由峰值83.23替代。[PDF p10/Table I](https://ieeexplore.ieee.org/document/10873364/)。

期刊同时给出16个PD-CIM连接LPDDR3-800、6.4GB/s总线的系统仿真，报告约15.3倍单宏性能。它是仿真扩展，不是16宏实体系统实测。训练任务标签也没有完整公开optimizer、master权重、每个训练步骤执行位置的契约；可报告该任务精度与能效，不能据此补造全部训练状态均在宏内。[PDF p10/VII-A](https://ieeexplore.ieee.org/document/10873364/)。

## 3. CWM把转置变成访问方式，代价转移到控制和布线

双模式转置宏11475654使用两块CWM-SRAM。每块由64行、256列组成，即64×64个4位权重单元。逻辑矩阵第i行循环右移i项存储；FF时读取同一物理行，BP时沿对角读取，便得到原始矩阵的列。两种方向共用256位输出端口和后续数字MAC，activation rotate-and-align负责让输入与已移位权重匹配。[PDF p3–5/Fig4–7](https://ieeexplore.ieee.org/document/11475654/)。

下面是我们构造的2×2教学示意，说明“共享端口”不等于改变矩阵：

```text
逻辑W = [a b]     物理P = [a b]
        [c d]             [d c]
```

第1行物理读出[d,c]时，将输入[x0,x1]循环排列为[x1,x0]，结果仍是cx0+dx1。原第0列[a,c]由P[0,0]和P[1,1]的对角选择获得。N维一般映射可写为P[i,(j+i) mod N]=W[i,j]。它保存同一个矩阵，只改变存储位置和读取路径；并不自动解决按不同轴量化时的尺度关系。[原文映射依据：PDF p4–5/Fig5](https://ieeexplore.ieee.org/document/11475654/)。

该结构仍是标准6T读时序：预充BL，选择FF或BP WL，关闭WL，再sense；读取值在compute cycle保持复用。row-select与系统时钟同步并经过PVT时序分析，不能把它描述为无约束地同时打开两套读取方向。对角信号占用M2/M3/M4，FF使用M5；阵列相对基础实现增加46.5%面积。节省第二套MAC的同时，行控制、布线空间与旋转逻辑承担了成本。[PDF p4–5/Fig6–7](https://ieeexplore.ieee.org/document/11475654/)。

## 4. Accurate只约束后级数字算术，不能取消前级量化

SFME先把同一向量的尾数按最大指数右移，再按符号转补码，形成小数点在sign之后的signed fixed-point数据。BF16存为signed8位，FP8存为signed4位；VWPA用64组weight shared-exponent寄存器，把粗粒度layer-wise对齐改为vector-wise对齐，再结合输入共享指数与post-MAC指数修正。[PDF p5–6/Fig8–10](https://ieeexplore.ieee.org/document/11475654/)。

sign必须算入这4/8位。Fig8的BF16输入是sign、8位指数、7位fraction，加入隐藏1后若把完整有效数和sign都保留，需要9位；实际signed8位不能在同一个字内保留全部这些信息。E4M3的隐藏1加3位fraction加sign同样超过signed4位可用宽度，指数差右移还会继续丢低位。因此accurate模式可理解为对已编码、已对齐操作数使用精确数字乘加路径，不能理解为原始BF16/FP8到输出全流程IEEE逐位精确。[PDF p5–6/Fig8](https://ieeexplore.ieee.org/document/11475654/)。

INT4与FP8模式让上下两块存两套4位数据，一MAC周期完成两个64项点积。INT8/BF16把高低4位分别放两块，activation高4位和低4位分两周期送入；重组时要区分signed–signed、unsigned–signed、signed–unsigned和unsigned–unsigned四种4位乘法。将低半字也当signed会改变8位数值，故quad-mode multiplier是统一INT/FP路径的重要细节。[PDF p3–6/Fig4/Fig9/Eq2](https://ieeexplore.ieee.org/document/11475654/)。

近似模式另有两层误差：DM-MUL的broken-array路径舍弃低六个部分积，DM-ADD用LOA把低段FA替换成OR，结合图示bias补偿。这里的OR没有“所有位不同时为1”的精确前提，所以可能丢失进位。50,000个随机样本的期刊原文指标明确叫MRED，数值5.3%，不能当网络损失或分类准确率下降。会议10904659原版却写NMED，并定义为平均绝对误差除最大输出，故两个版本分别保留名称与定义，不能统一替换或默认同一种归一化。均值接近零只能说明所测样本的系统偏差较小，不能证明任意输入或长链累加误差抵消。[期刊PDF p6–7/Fig11–13](https://ieeexplore.ieee.org/document/11475654/)，[会议PDF p1/Fig14.5.5相关正文](https://ieeexplore.ieee.org/document/10904659/)。

VWPA的100个随机矩阵向量点积仿真，将平均相对误差从1.84%降至0.25%，观测最大误差从近10%降至2%以下。这是小样本仿真证据，不能当整个输入域的误差上界，也不能据此宣布accurate模式没有量化误差。[PDF p8/Fig16](https://ieeexplore.ieee.org/document/11475654/)。

## 5. 训练中host和宏的边界需要写出来

期刊明确描述训练框架：先随机初始化权重，宏执行FF；输出读回host计算loss与gradient，再切换BP，把梯度送回进行后续更新，循环到收敛。ViT-S/ImageNet的BF16损失曲线接近FP32，FP8仍可收敛但降幅更大。它支持host协同训练这一结论，不支持把loss、全部梯度、optimizer状态和写回舍入都自动归入宏。[PDF p8/Fig18及相邻正文](https://ieeexplore.ieee.org/document/11475654/)。

Table II还规定BP只用FP8或BF16的accurate模式。在0.9V、50%权重稀疏、50%toggle条件下，FP8 FF accurate为51.1、BP为49.9 TFLOPS/W；BF16 FF accurate为12.8、BP为12.5。approximate BP栏是空值，不能用近似FF的能效补齐。[PDF p9/Table II](https://ieeexplore.ieee.org/document/11475654/)。

真实模型稀疏/翻转条件下，ViT-S推理采用approximate FP8，宏能效65.2 TFLOPS/W；训练采用高精度BF16，宏能效10.5。正文明确排除片外数据搬移及片上control能量，故它们不是整个RISC-V SoC加host的训练/推理系统能效。原文没有完整列出dW归约、SGD/Adam、master副本精度、写回舍入及更新调度，报告应留白。[PDF p9/VI-A](https://ieeexplore.ieee.org/document/11475654/)。

物理转置也不保证数值梯度自动一致。若前向存储矩阵为量化后的Wq，那么读取Wqᵀ能提供同一已量化线性算子的转置；若反向另按列重新分组量化，得到的矩阵未必等于Wqᵀ。尺度在哪一侧乘回，需要按真实forward/backward契约核对；本报告前章给出的量化与转置不交换反例仍适用，但不是作者已经实现的额外机制。

## 6. 正式PDF中的数字冲突与可采用结果

以下差异经过实际原图核对，不能一边加caveat、一边继续传播错误单位或交换后的模式数值。

| 项目 | 明确图表/结构 | 正文差异与采用依据 |
|---|---|---|
| 容量 | Table III为32 Kb；两块4×64×64位合32768位，即4 KiB | 摘要、正文、结论写32 kB，相差八倍；按表和结构报告 |
| FP8共享指数 | Fig8：E4M3为4位，E5M2为5位 | p6文字反写；按输入格式与图报告 |
| FP8访问时间 | Table I/III及Fig21：AP 2.5ns、AC 2.7ns，0.9V | p10文字反写；图中2.5ns只有approximate通过 |
| 浮点质量指标 | 期刊Fig13为MRED 5.3% | 会议10904659 p1称NMED并明示最大输出归一化；分版本保留，不混用名称或定义 |

Table III的平均能效使用50% input toggle，FP8 E4M3 approximate为68.8–192.3、accurate为51.1–145.8 TFLOPS/W（0.9到0.55V），权重零比例固定50%。10% toggle下峰值另为approximate 143–400、accurate 106.4–303.4。toggle率不是输入零比例；192.3也不是所有条件下的最高峰值。[PDF p9–11/Fig19/Table III](https://ieeexplore.ieee.org/document/11475654/)。

| FP8任务 | Approximate损失 | Accurate损失 |
|---|---:|---:|
| ResNet18/CIFAR10 | 0.42pp | 0.40pp |
| VGG19/CIFAR100 | 1.24pp | 1.00pp |
| ViT-S/ImageNet | 1.78pp | 1.33pp |

BF16在这三个任务的AP/AC损失分别0.05/0.01、0.29/0.10、0.60/0.03个百分点。即使保持accurate数字算术，FP8在较复杂任务上仍有超过1个百分点的损失，不能用“基本小于1%”代替具体格式/任务结果。[PDF p11/Table III](https://ieeexplore.ieee.org/document/11475654/)。

宏面积0.043mm²与1.8×1.8mm²整die不同；后者还含RISC-V SoC、测试逻辑、PLL和global SRAM。CWM减少MAC重复并不消除外围接口成本，Fig20的INT4 accurate拆分还显示控制13.7%、AHB/APB合12.0%的功耗。不同表的宏能效、接口拆分和整体系统边界要按原文逐项对应，不能在相乘或相除时混用分母。[PDF p10/Fig20–22](https://ieeexplore.ieee.org/document/11475654/)。

## 7. 两条技术路线如何与已有论文比较

PD-CIM利用可变尾数的空格和无进位条件，保持所选编码域内的等价计算；POSIT近似宏11113258根据结果尾数需求省掉计算；双模式转置宏则把准确数字路径与明确有损的BAM/LOA路径放在同一宏。三者优化对象不同，不能因为都称FP或都含OR门，就比较一个未注明格式、稀疏和分母的TFLOPS/W数字。

对训练，至少同时列出原始格式到工作尾数的转换、前向与反向使用的算子、转置后尺度、权重更新与辅助状态、host参与和能量边界。两篇期刊原文让这些边界更清楚，也留下未完全说明的内部舍入与更新细节；本章没有用通用推导替作者补齐它们。
