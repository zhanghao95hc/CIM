# SRAM Digital Compute-in-Memory 文献库

以 **2020—2026 年 ISSCC 的 SRAM 数字存内计算（DCIM）论文**为主线，补充对应 JSSC 扩展版及关键 VLSI / CICC 论文。检索截止日期：2026-12-02。

当前正在进行全文下载、分类、逐篇分析和指标核对。检索记录不等于已取得全文；以文献台账中的下载状态和证据等级为准。

## 阅读入口

- [可检索分类目录](reports/分类目录.html)：按年份、分类和全文状态筛选。
- [技术综述](reports/技术综述_2020-2026.md)：演进路线、关键取舍和可执行研究方向。
- [逐篇文献分析](reports/逐篇文献分析.md)：架构、指标条件、技术评析、未知项和来源。
- [补充文献与指标可比性](reports/补充文献与指标可比性.md)：会议 / 期刊关系及原文指标核对。
- [全文下载台账](reports/全文下载台账.md)：已下载文件和待补全文。
- [文献范围与排除清单](reports/文献范围与排除清单.md)：检索边界和容易误收的论文。
- [BibTeX](reports/references.bib) 与 [结构化总台账](reports/文献总台账.json)。

本地合订 PDF 位于 `output/pdf/`。本轮原文下载尚未全部完成，不能把有索引记录理解为已取得或已精读全文。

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

## 全文校验

每篇成功归档的 PDF 应记录来源 URL、文件大小、页数及 SHA-256。HTML 登录页或错误页不能记为成功下载。讲稿与 press kit 不能记为论文原文。

## 重建与检查

使用安装了 `pypdf`、`reportlab` 的 Python；PDF 合订脚本使用 Windows 宋体。

```powershell
python scripts/build_library.py
python scripts/render_report.py
python scripts/validate_library.py
```

`build_library.py` 合并人工核验的记录并保留来源，不会自动补猜缺失值。原文下载仍通过用户已授权的 IEEE 会话或明确公开的作者 / 机构来源取得。

## Git

本地仓库使用 `main` 分支，`origin` 连接到 [zhanghao95hc/CIM](https://github.com/zhanghao95hc/CIM)。
