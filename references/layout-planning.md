# Recommend a layout for virtual-96 results

**English** | [简体中文](layout-planning.zh-CN.md)

Use this reference when the user provides original plate layouts and sample meanings and wants a recommendation. The agent interprets and recommends; `scripts/build_plate_map.py` validates and converts the resulting well allocation. An existing consolidation template can instead be preserved when requested.

## Understand the input and analysis question

Build an occupied-well inventory with stable sample IDs and explicit source plate/well coordinates. Use the provided legend to interpret community or strain, day, treatment and dose/phase where relevant, and replicate ID. Distinguish biological replicates, technical aliquots and matched culture lineages across days. A culture sampled on multiple days remains linked to its lineage. Keep empty, missing, control, reserved and already occupied positions distinct. Ask about unresolved labels or blocks when their meaning affects the recommendation; record pending values rather than inventing them.

The same replicate number in two treatments does not establish biological pairing. Use the experiment's defined pairing or lineage key, and retain the independence of distinct cultures when organizing or interpreting repeats.

Identify the main comparisons: replicate agreement at a time point, change within a culture over days, treatment versus control within community/day, or differences among communities. If no priority is given, state a reasonable analysis goal from the experiment description and compare alternatives. Ask when different plausible goals would change the recommendation materially.

Separate hard constraints from preferences. Hard constraints can include fixed destinations, MCA transfers preserving source geometry, different operations in different quadrants, declared control positions, deck capacity and usable wells. Preferences can include neighboring replicates, chronological ordering, fewer plates or fewer FCA moves. Do not import the old project's layout as a universal rule.

## Compare feasible candidates

Consider the options that fit this batch; compare at least two distinct feasible arrangements when there is a meaningful choice. If fixed constraints determine the layout, explain that constraint instead of inventing alternatives.

| Organization | When it helps | What to check |
|---|---|---|
| Replicates adjacent within each community/day/treatment | Reading repeat agreement in a returned plate; consistent row or column blocks | Which kind of replicate is adjacent; local concentration and actual processing batches; adjacency is a preference, not a requirement |
| Same day grouped together | Comparing communities or treatments at one time point | Whether longitudinal pairs cross returned plates; whether day is inseparable from an actual processing batch |
| Community or matched lineage with chronological days | Inspecting time courses and preserving paired identities | Capacity of a complete series; treatment comparisons; consistent placement when a series spans plates |
| Complete comparison groups balanced over plates/batches | Comparing treatments or other factors measured in several processing batches | Which factors are shared within a batch; preserve matched groups where feasible and record any unavoidable separation |

Evaluate grouping at virtual-plate, physical-plate and actual extraction/PCR-batch levels separately. A virtual plate's R tag identifies its returned data; it does not by itself establish an extraction or PCR batch. If each treatment or day occurs only in a different actual batch, flag that their effects cannot be separated from batch with the available layout. Where feasible, keep the levels of a primary comparison within each processing block or balance them over blocks. Restricted randomization can be offered when allowed by the transfer and identity constraints; record the seed and allocated map if used. Randomize sample allocations within permitted wells or batches, then derive physical coordinates using the fixed virtual-to-quadrant map. A separate metadata-sorted analysis view can aid reading while the actual well map remains explicit.

For each candidate, calculate the virtual and physical plate counts, occupied/control/reserved/empty wells, and splits of important comparison groups from the actual allocation. Also describe FCA/MCA feasibility and deck setups. Count capacity after fixed occupants and declared reservations. An unassigned quadrant's availability must be verified. State how plates are shared when simple `ceil(virtual plates/4)` packing is constrained. Recommend one feasible option with reasons and limitations. Use these criteria as decision support; do not claim a globally optimal layout or guaranteed statistical performance without a corresponding method and evidence.

## Show how the returned results will be read

For each virtual plate, provide its ID, content summary, row/column meaning, and R tag if assigned. Reuse the same coordinate semantics across comparable plates where practical. Label exceptions and residual plates. The fact that results arrive by virtual plate does not require all biological comparisons to be confined to one returned file.

Retain community, day, treatment, replicate type/ID, lineage and known processing-batch IDs in the per-sample metadata. Record the verified returned plate and well keys. Join plate-organized results to the canonical map using the verified returned plate ID and virtual well, with pool/run scope when needed; resolve R/F tags through `PoolID + RTag + FTag` when that is the returned key. Check key uniqueness and spelling/orientation. Unrecognized result keys and expected sequenced samples absent from the return must be reported. Preserve the input result type, such as a count table or sequence-file manifest, instead of assuming every return has the same format. Once joined, the metadata supports regrouping by day, treatment or replicate across plates.

Synthetic illustration: eight communities, four days and three replicates give `8*4*3=96` samples. One readable virtual plate can use rows A–H for communities and column blocks 1–3, 4–6, 7–9 and 10–12 for days 1–4, with replicates 1–3 within each block. An alternative keeps the same rows but uses blocks 1–4, 5–8 and 9–12 for replicates 1–3, with days in chronological order inside each block. Compare those layouts against the user's priority. They each require 96 sample wells; any declared controls or reservations need additional capacity or a changed allocation.

## Deliver the plan

Include the interpreted inventory and assumptions, a candidate comparison with actual counts, the recommended virtual-96 preview, and its row/column legend. Show several examples linking a hypothetical returned plate/well to source sample and analysis metadata. Identify supplied fixed constraints and any unresolved input. For planning-only work, deliver this proposal; when file generation is already authorized, use the selected recommendation to create the canonical map and requested transfer files. Keep the master metadata usable for later cross-plate analysis.

The batching considerations adapt the general blocking principles in the [NIST/SEMATECH experimental-design handbook](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm); the suggested coordinate organizations are workflow-specific planning options.

See [skill instructions](../SKILL.md) and [mapping schemas and helper](mapping.md).
