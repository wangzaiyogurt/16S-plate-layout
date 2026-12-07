# Plate map and lookup schemas

**English** | [简体中文](mapping.zh-CN.md)

`scripts/build_plate_map.py` validates normalized CSV inputs and derives outputs. First interpret the workbook or plate diagram and prepare explicit well-level rows. Use UTF-8 (with or without BOM), one header row and one record per line. Keep IDs as strings. Wells such as `A01` normalize to `A1`. Input wells must be valid 96-well coordinates.

To recommend an allocation from original well meanings, use [layout planning](layout-planning.md) first. The helper takes the selected allocation as input; analysis metadata such as community, day, treatment, replicate and lineage can pass through as additional mapping columns.

| Input | Columns | Notes |
|---|---|---|
| `placements.csv` | `VirtualPlate,Dest384Plate,Quadrant` | One row per virtual plate. Quadrant is `Q1`–`Q4`. Each physical plate and quadrant can be assigned only once. Identifiers are unique even under case-insensitive comparison. |
| `mapping.csv` | `VirtualPlate,VirtualWell,Status,SampleID,SourcePlate,SourceWell,TransferMethod` | `Status` is `Sample`, `Control`, `Empty` or `Reserved`. Sample/control rows include an ID and original source position. Valid methods are `FCA`, `MCA`, `Manual` and `AlreadyPlaced`. Empty/reserved rows carry a coordinate but no sample, source or transfer. Unlisted wells in an assigned quadrant default to `Empty`. |
| Optional mapping columns | `Sequence,SourceLabel,DestLabel,Volume_uL,FcaJob` | `Sequence=Yes/No` defaults to `Yes` for samples and is explicit for controls when generating sequencing lookup. FCA rows need the deck labels when exporting. `Volume_uL` can override the explicit command-line volume. `FcaJob` defaults to `default` and can be a lowercase ID such as `run-02`. Additional metadata columns pass through to the master map. |
| Optional `r_tags.csv` | `VirtualPlate,PoolID,RTag` and optional `FSet` | Supply together with `f_tags.csv` to generate a sequencing lookup. Assign one R tag per virtual plate to be sequenced. Use `FSet` if the F-to-well mapping differs between virtual plates. |
| Optional `f_tags.csv` | `VirtualWell,FTag` and optional `FSet` | One verified tag for each of the 96 wells in each used F set. Omit `FSet` when all plates use the same verified map. |

This helper assumes one destination per original source coordinate. For a request that explicitly splits one source into multiple aliquots, model and verify aliquot identity separately. Blank/no-source controls that are only reserved for future setup can be marked `Reserved`. Fill in their provenance and sequence assignment when the control setup is specified. Never interpret unassigned or reserved positions as confirmed available wells.

## Run

From the skill directory, use a new output folder:

```text
python scripts/build_plate_map.py --mapping mapping.csv --placements placements.csv --out-dir output
```

For both an FCA file and the sequencing lookup, add these options with the verified settings. The number here is a synthetic example:

```text
--fca --source-numbering column-major --dest-numbering column-major --fca-volume 7 --r-tags r_tags.csv --f-tags f_tags.csv
```

Column-major numerical wells are one-based. A 96-well plate uses `8*(column-1)+row+1` and a 384-well plate uses `16*(column-1)+row+1`, where `row` is zero-based. For example, on 96, `A1=1`, `B1=2`, `A2=9`. On 384, `A1=1`, `B1=2`, `A2=17`. When confirmed by the instrument, `row-major` is also supported and uses `row*columns+column`. Verify the actual FCA labware and index convention before use. Use `--source-label-header SourceLabel` if the importer requires that spelling instead of the default `SourceLable`.

## Outputs

- `plate-map.csv` includes all 384 positions on each listed physical plate. `Unassigned` marks an unassigned quadrant and `Empty` marks an empty position in an assigned quadrant. `Reserved` preserves explicitly held positions. Extra mapping columns are retained, and the script adds physical coordinates and any confirmed sequencing tags. Treat identifiers as text when importing into spreadsheets.
- `fca.csv` is produced for a single FCA job. Multiple jobs produce `fca-<job>.csv` files. Each has `SourceLable,SourceWell,DestLabel,DestWell,Volume` by default. Only `FCA` rows are exported. Each physical source/destination plate must have unambiguous deck labels within a job. Use `FcaJob` to split deck setups before export. The CSV describes transfers and does not run an instrument.
- `sequencing-lookup.csv` is produced when both tag tables are supplied. Each curated, sequenced sample or control has a unique `PoolID,RTag,FTag`, with virtual/physical coordinates and source/sample IDs. Match observed tags using the exact verified identifier or read-key convention used to build the lookup. Mark unresolved or ambiguous lookups for review rather than guessing their identities. Do not discard the original pool identifiers when tags are reused across pools.

## Synthetic checks

- A virtual `B3` is physical `C5`, `C6`, `D5` or `D6` in Q1, Q2, Q3 or Q4, respectively. `H12` in Q4 is physical `P24`.
- A source `A5` assigned to virtual `A1` in Q2 is physical `A2`. For column-major numbering, the FCA row uses source index `33` and destination index `17`. If a second source is assigned to MCA, both samples stay in the master map while FCA exports only the selected row.
- `Pool-A,R01,F01` and `Pool-B,R01,F01` can correspond to different source wells. Assigning `R01` to a second virtual plate in `Pool-A` produces an error. An empty/reserved position or a control marked `Sequence=No` contributes no sequencing lookup row.

See the [skill instructions](../SKILL.md) for the workflow and the [overview](../README.md) for installation and usage context.
