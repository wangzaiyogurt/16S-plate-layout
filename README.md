# 16S Plate Layout

**English** | [简体中文](README.zh-CN.md)

An Agent Skill for consolidating original culture plate maps into virtual 96-well plates and physical 384-well plates, exporting selected FCA transfers, and tracing pooled 16S sequencing labels to original samples. The package follows the [Agent Skills format](https://agentskills.io/specification).

## Workflow

- Link original source plate/well, virtual 96 plate/well, and physical 384 plate/well in one canonical map.
- Export the transfers assigned to FCA using the confirmed volume, deck labels, and well numbering.
- Resolve `PoolID + RTag + FTag` to a virtual plate and well, then to the original sample. Each R tag identifies a virtual 96 plate, and each of its 96 F tags identifies one well in that plate.

## Documentation

- [Skill instructions](SKILL.md)
- [Mapping schemas, numbering, and helper usage](references/mapping.md)

Each document links to its Chinese edition at the top. Both editions describe the same workflow and use the same helper. Match the conversation language to the user while preserving the declared CSV field names and tag identifiers.

## Installation

To load the skill in a compatible agent, place the entire `16s-plate-layout/` directory in the agent's documented skill directory or use its skill installer. The agent needs access to the `references/` and `scripts/` folders so their relative links resolve. Agents that accept local instructions can read `SKILL.md` directly along with the linked reference. Installation paths and automatic discovery depend on the client.

The standard entry point is `SKILL.md`. The Chinese edition is `SKILL.zh-CN.md`, available through its language link. The optional helper `scripts/build_plate_map.py` requires Python 3.9+ and uses only the standard library.
