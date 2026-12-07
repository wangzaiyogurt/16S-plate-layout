---
name: 16s-plate-layout
description: Recommend, map, and audit 16S sample layouts from original culture plates through virtual 96-well plates to physical 384-well plates. Use to compare grouping by replicate, day or treatment for analysis, consolidate occupied wells, export FCA transfers, or trace sequencing results returned by virtual 96 plate using pool and R/F tags.
---

# 16S plate layout

**English** | [简体中文](SKILL.zh-CN.md)

Use the user's preferred language for discussion and written explanations. Preserve the declared CSV field names, plate identifiers, and primer tag identifiers in data files. Both language editions use the same helper and schemas.

## Coordinate and identity model

Culture plates can have project-specific occupied wells chosen to reduce cross-contamination. A layout consolidates individual samples into distinct destination wells. A virtual 96-well plate is an A–H × 1–12 coordinate grid associated with one interleaved quadrant of a physical 384-well plate. A direct transfer can use the original source and physical destination wells.

Each sequenced virtual plate carries one R tag. The F tag identifies one of its 96 virtual wells according to the supplied F-to-well map. Resolve pooled sequencing labels by `PoolID + RTag + FTag`: first identify the virtual plate, then its virtual well, then join to the original sample and physical well. Tags are identifiers from the verified sequencing configuration. Keep leading zeros and use the declared orientation or key convention.

In this workflow, sequencing results are returned by virtual 96-well plate. Treat that plate as the main unit for readable result organization, while retaining sample-level metadata to compare samples across returned plates. Record the actual result naming and well-key convention when available.

## Recommend a layout from sample meaning

The input can be an original plate map plus an explanation of each well; the user does not need to supply a consolidation rule. Read [layout planning](references/layout-planning.md) when a recommendation is needed. Interpret community, day, treatment, replicate type and any matched culture lineage before allocating wells. Separate fixed placements and operating constraints from preferences such as adjacent repeats or grouping days.

Compare feasible layouts around the user's main analysis question and the virtual-96 result format. Explain whether to group replicates, days, communities or treatments, with concrete plate counts, spare wells, comparisons that cross plates, and transfer complexity where the input permits calculation. Recommend one layout and state its tradeoffs. Check how factors are distributed across virtual plates, physical plates and known extraction/PCR batches; these are distinct identities. Keep complete comparison groups together or balanced across batches where feasible. Preserve fixed user layouts and document their limitations.

Provide the recommendation and a virtual-96 preview before preparing the transfer subset. For a planning-only request, deliver that proposal. If the user has authorized end-to-end planning and file generation, state the selected recommendation and proceed; resolve only missing meanings or constraints that materially change the result. The Python helper validates and converts an allocated layout; the agent performs the recommendation.

## Build the layout

1. Identify the authoritative input sheet, range, orientation, plate IDs and occupied wells. Check what merged blocks, blanks, slashes and control markings mean before expanding them into wells. A block label can identify its source region without providing individual sample names. When a source has only plate/well coordinates, record a stable source-derived ID and retain that provenance. Preserve explicit controls, omitted positions, existing occupants, and source metadata such as project, community, day and replicate where available.
2. Apply the selected recommendation or the user's fixed layout rules to obtain one virtual destination for each selected source well. Preserve supplied templates cell-for-cell where requested. Record placement of each virtual plate in exactly one physical plate plus quadrant. Check any existing destination map before extending a partially used plate. Keep existing labels that are used to join other tables, or record aliases explicitly.
3. Use the standard interleaved convention only when it matches the task. With virtual row `r` zero-based and column `c` one-based, the physical row index is `2*r + dr` and the physical column is `2*c - 1 + dc`. Q1 uses `(dr,dc)=(0,0)` with origin A1; Q2 `(0,1)` with A2; Q3 `(1,0)` with B1; Q4 `(1,1)` with B2. Check orientation, row/column order, corners, and at least one sample from each distinct source block. In a split or transpose, check both sides of the boundary.
4. Maintain one canonical table linking `SourcePlate + SourceWell`, a unique `SampleID`, `VirtualPlate + VirtualWell`, and `Dest384Plate + DestWell`. Attach placement, occupancy, and requested transfer method to that table. Reconcile source inclusion, controls, empties and reservations. Check duplicate sample IDs, virtual well and physical well collisions, and counts per source, virtual plate, physical quadrant, and transfer job. An unassigned quadrant can contain existing work outside the supplied input, so verify it before assigning wells there.

## FCA numerical well positions

For the confirmed FCA convention in this workflow, number wells down each column, then move to the next column (`column-major`), starting at 1:

- 96-well plate: positions 1–8 are A1, B1, C1, D1, E1, F1, G1, H1; position 9 is A2; position 96 is H12.
- 384-well plate: positions 1–16 are A1 through P1; position 17 is A2; position 384 is P24.

The numerical position is `rows*(column-1)+row+1`, where `row` is zero-based and `rows` is 8 or 16. Convert `SourceWell` using the real source plate geometry and `DestWell` using the real destination plate geometry. When transferring to a physical 384-well plate, derive its physical coordinate from the virtual well and quadrant first, then calculate its 384-well numerical position. Record the convention in the job configuration; the helper requires explicit source and destination numbering. Use a different order only when explicitly specified for the actual instrument/importer.

## Generate the requested outputs

- Layout or workbook: include the recommendation comparison and rationale when requested, physical 384 grid(s), virtual 96 grid(s), quadrant assignment, counts, and filterable source-to-destination trace. Describe each virtual plate's contents and row/column meaning so a returned 96-well result can be read consistently. Preserve analysis metadata and a stable result-to-sample join. Mark empties and reservations explicitly. Keep real sample names distinct from display labels and derived IDs. For a review-only request, inspect and explain the proposed mapping before producing transfer files.
- FCA CSV: select only the explicitly assigned FCA rows and use the real source and destination coordinates. Confirm the volume, numerical well order for both plate types, and worktable labels per job. A deck label can be reused for a different plate in a separate job with documented rebinding. Keep MCA/manual/existing transfers in the master layout. Use the actual importer header, including `SourceLable` when required by the local five-column format. Give the number of data rows and reconcile them to the FCA subset. This skill prepares files for review, with instrument execution requiring a separately authorized and verified method.
- Sequencing lookup: for each sequenced sample or control, record `PoolID`, `RTag`, `FTag`, virtual plate/well, original sample/position and physical position. Check that an R tag identifies only one virtual plate in a pool, and that F tags uniquely identify wells within the assigned F set. The same tags can be reused in different pools where the pool identifier is available. Preserve a separate record for unassigned, empty or reserved positions. If tag assignments are pending, deliver the layout and identify the missing metadata before claiming any sequencing lookup is ready.

## Verify before delivery

1. Reconcile the canonical table against the occupied-well inventory derived from the authoritative source, with explicit exclusions. Check for missing, extra or repeated samples and reconcile counts by source plate, virtual plate and physical quadrant. The helper validates curated input; checking its output counts alone cannot establish completeness against the original workbook.
2. Check the requested layout against the canonical table, including existing occupants, FCA/MCA assignments, split boundaries, transposes, quadrant origins and corners. Reverse-map physical positions to virtual positions to verify that each sample returns to its assigned virtual well. For a recommended layout, reconcile its grouping claims and capacity counts against the allocated wells and show how returned virtual-96 results join to the intended analysis groups.
3. Reopen each exported FCA CSV, decode both numerical well columns using the declared plate geometries and numbering, and compare source, physical destination, deck bindings and volume row by row against the requested FCA subset. Reconcile transfer counts and volumes per job; verify the importer header and exclusion of other transfer methods. This read-back check is part of the agent workflow and is separate from the helper's input validation.
4. When primer assignments are provided, verify that each sequenced sample resolves uniquely through `PoolID + RTag + FTag` to its virtual and original positions. When assignments are pending, record the lookup as incomplete.
5. Deliver a verification summary listing sample and transfer counts, checks performed, and unresolved items. Separate helper-enforced checks from source interpretation and independent output checks. Report an unresolved mapping or collision as a draft that needs correction.

For the reusable CSV schemas, numbering examples, and optional deterministic helper, read [the mapping reference](references/mapping.md). Normalize custom workbook inputs according to the task before using the helper. It runs on Python 3.9 or later with the standard library. Keep this workflow focused on metadata, layouts, file generation and lookup.
