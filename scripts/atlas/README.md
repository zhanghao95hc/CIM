# SRAM DCIM 演进图谱

三种成品共用 [38 页报告](../../reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.pdf)、[结构化证据](../../research/evolution/evolution_evidence.json) 和 [PPA 台账](../../research/evolution/ppa_comparisons.csv)。报告资料截至 2026 年 12 月 10 日。五条分支按主要问题归类，同一宏可以贡献多个节点。节点的横向位置表示公开年份，不表示直接技术继承。

## 使用方式

- [网页](../../reports/evolution/atlas/SRAM_DCIM_交互路线图.html)可单独下载并离线打开，无需服务器。点击分支名聚焦一条路线，点击节点可直接查看设计瓶颈、三步原理、技术算例及收益限制。每组对照标明方案名称和条件，原始口径可展开查看。在「工况对比」切换有效输出数、换行频率、输入并行度、集成范围和累计收益。在「PPA 台账」点击记录展开来源和条件。原文链接需要联网，部分论文可能需要订阅。跳转报告页码需要上级目录保留原 PDF。
- [PPT](../../reports/evolution/atlas/SRAM_DCIM_演进与PPA.pptx)前 20 页梳理路线与定量对比。放映时点击第 3 页的分支技术名或第 4 页的早期设计名，跳到第 21 至 54 页中的对应讲解，再点击右上角返回。教学示例用于解释电路原理，实测及仿真数据见对应页的说明或备注。内嵌表格、图表和备注可编辑。编辑图表后需同步核对页标题、解释及备注。
- [一页图](../../output/pdf/SRAM_DCIM_技术演进一页图.pdf)建议使用 A3 横向。网页的打印样式也能输出这张图。

## 更新与生成

在仓库根目录运行。阅读成品无需安装生成工具。

1. 使用 Python 3.10 或更高版本运行 `python scripts/atlas/build.py`。脚本只用标准库，核对 PDF 摘要、节点顺序和所选对照行归属，复算 126 组变化，输出离线 HTML 和临时数据 `tmp/atlas/data.json`。更新研究后须先复核报告页码、节点顺序和数值，再改动脚本内的摘要与数量检查。
2. `nodes.txt` 保存原有摘要。`lessons.txt` 按节点 ID 存储网页与 PPT 共用的技术讲解，每段有 11 行，依次为节点键、问题、三步机制、算例题名、表头和三行数据、算例解读。`comparisons.txt` 为有前后数值的节点补充中文图例和对照条件。代表对照行以 CSV 表头之后的第一条为 0，短横线表示没有可复算的成对数值。`reader.js` 内的工况数据也按此行号定位。相对变化为新值除以基线再减 1。能效和单位操作能量只在同等有效工作量下互为倒数。
3. 安装 Chrome 并让 Node.js 能解析 Playwright 后运行 `node scripts/atlas/poster.cjs` 导出一页图。核对导出页数和底部来源行。
4. PPT 构建使用 Windows、微软雅黑、Node.js、Python 和提供 `@oai/artifact-tool` 的 Codex 演示文稿运行环境。将 `RUNTIME_NODE`、`RUNTIME_NODE_MODULES`、`RUNTIME_PYTHON` 和 `SKILL_DIR` 分别设为 Node 可执行文件、依赖目录、Python 可执行文件及包含 `container_tools` 的演示文稿技能目录。运行 `./scripts/atlas/slides.ps1`。构建器生成原生图表和表格，`workbooks.py` 给内嵌工作表补充来源行，并写入 34 组往返跳转链接。PPT 临时文件与校验记录位于 `tmp/atlas-<运行环境名>`。

## 发布前核对

运行 `python scripts/atlas/verify.py`，核对网页与 PPT 的 34 组讲解、算例及来源，并检查 54 页幻灯片、44 个表格、10 个图表工作簿和 68 个内部跳转链接。

逐个检查 34 个节点能否跳转到对应台账。筛选全部前后对照应有 126 组，清空筛选应有 203 条。S2D-CIM 从单路输出切换到满载，脉动相对广播的能效变化应由 +475.93% 变为 −62.34%。核对 PPT 第 12 页图表与该对照一致。7 项边界或待核节点仅作背景索引，不能把所有节点或对照组当成独立芯片。
