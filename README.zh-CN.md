# 16S 样品板位重排

[English](README.md) | **简体中文**

这个 Agent Skill 根据原始培养板排布和逐孔含义，推荐便于分析的方案，将样品重排到虚拟96孔板和实体384孔板，导出指定样品的 FCA 转移表，并将16S混库测序标签追溯到原始样品。本流程的测序结果按虚拟96孔板返回。目录结构遵循 [Agent Skills 格式](https://agentskills.io/specification)。

## 工作流程

- 提供原始排布并说明各孔的群落、天数、处理和重复含义，agent可围绕分析目标比较分组方式并推荐方案，无需预先给出合并规则。
- 用一张逐孔总表连接原始来源板和孔位、虚拟96板和孔位，以及实体384板和孔位。
- 按已确认的体积、工作台标签和孔号规则，导出分配给 FCA 的转移记录。
- 通过 `PoolID + RTag + FTag` 定位虚拟96板及其孔位，再追溯原始样品。每个 R 标记识别一块虚拟96板，96种 F 标记分别识别板内的96个孔位。

## 文档

- [Skill 中文主说明](SKILL.zh-CN.md)
- [排布推荐与虚拟96结果组织](references/layout-planning.zh-CN.md)
- [孔位字段、编号规则与脚本用法](references/mapping.zh-CN.md)

每份文档顶部都有对应语言的切换链接。中英文版使用相同的工作流程和脚本。与用户交流时使用用户偏好的语言，数据文件中的 CSV 字段名和引物标签标识按既定规则保留。

## 安装

将完整的 `16s-plate-layout/` 目录放入所用 agent 文档指定的 skill 目录，或使用该 agent 的 skill 安装工具。安装时保留 `references/` 和 `scripts/`，使文档中的相对链接可正常访问。支持读取本地指令的 agent 也可以直接阅读 `SKILL.md` 及其引用文档。安装位置和自动发现方式取决于具体客户端。

标准入口文件为 `SKILL.md`，通过其中的语言链接可查看中文版本 `SKILL.zh-CN.md`。可选脚本 `scripts/build_plate_map.py` 需要 Python 3.9 或更高版本，仅使用 Python 标准库。
