# 板位与测序追溯表结构

[English](mapping.md) | **简体中文**

`scripts/build_plate_map.py` 用于校验规范化的 CSV 输入并生成输出。先理解工作簿或板位示意图，再整理为明确的逐孔记录。CSV 使用 UTF-8 编码，可带 BOM，第一行为表头，其后每行一条记录。所有编号按字符串保存。`A01` 等孔位会规范为 `A1`。输入孔位必须是有效的96孔板坐标。

需要根据原始孔位含义推荐分配方案时，先使用[排布推荐参考](layout-planning.zh-CN.md)。脚本接收选定的逐孔分配方案；群落、天数、处理、重复和培养谱系等分析元数据可作为额外映射字段传递到总表。

| 输入 | 字段 | 说明 |
|---|---|---|
| `placements.csv` | `VirtualPlate,Dest384Plate,Quadrant` | 每块虚拟板一行，象限使用 `Q1`–`Q4`。每个“实体板＋象限”只能分配一次。编号在不区分大小写的比较下也必须唯一。 |
| `mapping.csv` | `VirtualPlate,VirtualWell,Status,SampleID,SourcePlate,SourceWell,TransferMethod` | `Status` 使用 `Sample`、`Control`、`Empty` 或 `Reserved`。样本和对照记录包含编号及原始来源位置。移液方式使用 `FCA`、`MCA`、`Manual` 或 `AlreadyPlaced`。空孔和预留孔记录包含孔位坐标，样本、来源和移液字段留空。已分配象限内未列出的孔默认记为 `Empty`。 |
| 可选映射字段 | `Sequence,SourceLabel,DestLabel,Volume_uL,FcaJob` | `Sequence=Yes/No` 控制是否生成测序追溯记录，样本默认使用 `Yes`，对照在生成测序追溯表时需要明确指定。导出 FCA 时，相应记录需要提供工作台板标签。`Volume_uL` 可覆盖显式指定的命令行体积。`FcaJob` 默认为 `default`，也可使用 `run-02` 等小写任务编号。其他元数据字段会保留在逐孔总表中。 |
| 可选的 `r_tags.csv` | `VirtualPlate,PoolID,RTag`，可附加 `FSet` | 与 `f_tags.csv` 一起提供，用于生成测序追溯表。为每块参与测序的虚拟板分配一个 R 标记。当不同虚拟板的 F 标记与孔位对应关系不同时，使用 `FSet` 区分。 |
| 可选的 `f_tags.csv` | `VirtualWell,FTag`，可附加 `FSet` | 每个使用的 F 标记集合都应为96个孔分别提供一个经过核实的标记。所有板共用同一份已核实的 F 孔位映射时，可以省略 `FSet`。 |

此脚本按“一个原始来源坐标对应一个目标位置”处理。如果用户明确要求把一个来源分成多份，应另外建立并核对分装样品的身份。仅为后续设置预留的空白或暂缺来源的对照，可以标记为 `Reserved`。确定对照设置后，再补充来源信息及是否测序。未分配或预留的位置，其可用性需要另行核实。

## 运行

在 skill 目录中运行，并使用一个新的输出文件夹。

```text
python scripts/build_plate_map.py --mapping mapping.csv --placements placements.csv --out-dir output
```

同时生成 FCA 文件和测序追溯表时，附加以下选项，并使用经过核实的设置。这里的数值仅用于合成示例。

```text
--fca --source-numbering column-major --dest-numbering column-major --fca-volume 7 --r-tags r_tags.csv --f-tags f_tags.csv
```

按列优先排列的数字孔号从1开始。96孔板使用 `8*(column-1)+row+1`，384孔板使用 `16*(column-1)+row+1`，其中 `row` 从0开始。例如，96孔板中 `A1=1`、`B1=2`、`A2=9`，384孔板中 `A1=1`、`B1=2`、`A2=17`。仪器的编号规则经确认后，也可以选择按行优先的 `row-major`，公式为 `row*columns+column`。使用前应核实实际 FCA 板型定义及孔号规则。如果导入程序要求表头使用 `SourceLabel`，通过 `--source-label-header SourceLabel` 指定，默认表头保留 `SourceLable` 的拼写。

## 输出

- `plate-map.csv` 包含所列每块实体板的全部384个位置。`Unassigned` 表示该象限尚未分配，`Empty` 表示已分配象限内的空孔，`Reserved` 表示明确预留的位置。其他映射字段会保留，脚本还会添加实体孔位及已确认的测序标记。将文件导入电子表格时，编号字段按文本处理。
- 单个 FCA 任务生成 `fca.csv`，多个任务分别生成 `fca-<job>.csv`。默认表头为 `SourceLable,SourceWell,DestLabel,DestWell,Volume`。仅导出移液方式为 `FCA` 的记录。同一任务中，实体来源板和目标板的工作台标签必须能够明确对应到板子。导出前，可通过 `FcaJob` 区分不同的工作台装板安排。CSV 记录移液对应关系，仪器操作由工作站方法执行。
- 同时提供两份标记表后，生成 `sequencing-lookup.csv`。每个已整理并参与测序的样本或对照都有唯一的 `PoolID,RTag,FTag` 组合，并附有虚拟与实体坐标、来源位置及样本编号。匹配观测到的标记时，使用建立追溯表时核实的标识符或读段识别规则。无法匹配或存在歧义的结果应标记待核对。跨混库复用标记时，保留原始混库编号。

## 合成样例核对

- 虚拟孔 `B3` 在 Q1、Q2、Q3、Q4 中分别对应实体孔 `C5`、`C6`、`D5`、`D6`。Q4 中的 `H12` 对应实体孔 `P24`。
- 来源孔 `A5` 被安排到 Q2 的虚拟孔 `A1` 时，实体目标为 `A2`。按列优先编号时，FCA 记录使用来源数字孔号 `33` 和目标数字孔号 `17`。如果另一个来源被安排为 MCA 移液，两个样本都保留在总表中，FCA 文件仅导出所选的 FCA 记录。
- `Pool-A,R01,F01` 和 `Pool-B,R01,F01` 可以对应不同来源孔。如果在 `Pool-A` 中再为另一块虚拟板分配 `R01`，脚本会报告错误。空孔、预留孔以及标记为 `Sequence=No` 的对照均不会生成测序追溯记录。

完整工作流程见[中文版 skill 主说明](../SKILL.zh-CN.md)，安装和使用概览见[中文版说明](../README.zh-CN.md)。
