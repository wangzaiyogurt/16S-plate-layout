"""Build plate, transfer, and pooled sample lookup CSVs from curated metadata."""

import argparse
import csv
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


ROWS96 = "ABCDEFGH"
ROWS384 = "ABCDEFGHIJKLMNOP"
QUADRANTS = ("Q1", "Q2", "Q3", "Q4")
WELL_FIELDS = ["VirtualPlate", "VirtualWell", "Status", "SampleID", "SourcePlate",
               "SourceWell", "TransferMethod"]
OPTIONS = ["Sequence", "SourceLabel", "DestLabel", "Volume_uL", "FcaJob"]
DERIVED = ["Dest384Plate", "Quadrant", "DestWell", "PoolID", "RTag", "FSet", "FTag"]
LOOKUP_FIELDS = ["PoolID", "RTag", "FTag", "FSet", "SampleID", "Status",
                 "VirtualPlate", "VirtualWell", "SourcePlate", "SourceWell",
                 "Dest384Plate", "Quadrant", "DestWell"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        headers = [name.strip() for name in (reader.fieldnames or [])]
        require(all(headers) and len(headers) == len(set(headers)),
                f"{path.name}: blank or duplicate header")
        missing = set(required) - set(headers)
        require(not missing, f"{path.name}: missing columns {', '.join(sorted(missing))}")
        reader.fieldnames = headers
        rows = []
        for row in reader:
            require(None not in row and all(value is not None for value in row.values()),
                    f"{path.name}:{reader.line_num}: incorrect number of fields")
            cleaned = {key: value.strip() for key, value in row.items()}
            if any(cleaned.values()):
                rows.append(cleaned)
    return headers, rows


def coordinates(well, row_letters):
    match = re.fullmatch(r"([A-Z])0?([1-9][0-9]?)", well.upper())
    columns = 12 if row_letters == ROWS96 else 24
    require(match and match[1] in row_letters and int(match[2]) <= columns,
            f"Invalid well {well!r} for {len(row_letters) * columns}-well plate")
    return row_letters.index(match[1]), int(match[2])


def normalize_well(well):
    row, col = coordinates(well, ROWS96)
    return f"{ROWS96[row]}{col}"


def well_number(well, row_letters, numbering):
    row, col = coordinates(well, row_letters)
    if numbering == "column-major":
        return len(row_letters) * (col - 1) + row + 1
    return row * (12 if row_letters == ROWS96 else 24) + col


def case_key(*strings):
    return tuple(value.casefold() for value in strings)


def register(seen, key, message):
    require(key not in seen, message)
    seen.add(key)


def check_spelling(identifiers, value, kind):
    require(identifiers.setdefault(value.casefold(), value) == value,
            f"Inconsistent spelling for {kind} {value}")


def read_placements(path):
    _, rows = read_csv(path, ["VirtualPlate", "Dest384Plate", "Quadrant"])
    require(rows, "Placements must contain at least one virtual plate")
    plates = {}
    quadrants = {}
    virtual_ids = set()
    occupied_quadrants = set()
    physical_ids = {}
    for row in rows:
        virtual = row["VirtualPlate"]
        physical = row["Dest384Plate"]
        quadrant = row["Quadrant"].upper()
        require(virtual and physical and quadrant in QUADRANTS, f"Invalid placement {row}")
        check_spelling(physical_ids, physical, "physical plate")
        register(virtual_ids, virtual.casefold(), f"Duplicate virtual plate {virtual}")
        register(occupied_quadrants, case_key(physical, quadrant),
                 f"Duplicate physical quadrant {physical}/{quadrant}")
        plates[virtual] = (physical, quadrant)
        quadrants[(physical, quadrant)] = virtual
    return plates, quadrants, physical_ids.values()


def read_mapping(path, plates):
    headers, rows = read_csv(path, WELL_FIELDS)
    require(not set(headers).intersection(DERIVED),
            "Mapping includes output-only columns. Supply virtual coordinates and separate placements.")
    sample_ids, source_keys = set(), set()
    mapping, source_ids = {}, {}
    for row in rows:
        virtual = row["VirtualPlate"]
        require(virtual in plates, f"Missing placement for virtual plate {virtual!r}")
        row["VirtualWell"] = normalize_well(row["VirtualWell"])
        key = (virtual, row["VirtualWell"])
        where = "/".join(key)
        require(key not in mapping, f"Duplicate virtual well {where}")
        status = row["Status"].title()
        row["Status"] = status
        sequence = row.get("Sequence", "").title()
        require(sequence in ("", "Yes", "No"), f"Invalid Sequence at {where}")
        if status in ("Sample", "Control"):
            require(row["SampleID"] and row["SourcePlate"] and row["SourceWell"],
                    f"Sample ID and source position required at {where}")
            row["SourceWell"] = normalize_well(row["SourceWell"])
            row["TransferMethod"] = {
                "fca": "FCA", "mca": "MCA", "manual": "Manual", "alreadyplaced": "AlreadyPlaced",
            }.get(row["TransferMethod"].casefold(), "")
            require(row["TransferMethod"], f"Invalid TransferMethod at {where}")
            register(sample_ids, row["SampleID"].casefold(), f"Duplicate sample ID {row['SampleID']}")
            source = (row["SourcePlate"], row["SourceWell"])
            check_spelling(source_ids, source[0], "source plate")
            register(source_keys, case_key(*source), f"Duplicate source coordinate {'/'.join(source)}")
            row["Sequence"] = sequence or ("Yes" if status == "Sample" else "")
        else:
            require(status in ("Empty", "Reserved"), f"Invalid Status at {where}")
            sample_fields = WELL_FIELDS[3:] + OPTIONS
            require(not any(row.get(field) for field in sample_fields),
                    f"{status} position {where} has sample, transfer or sequencing metadata")
        mapping[key] = row
    extra = [field for field in headers if field not in WELL_FIELDS + OPTIONS]
    return mapping, extra


def apply_tags(mapping, plates, r_path, f_path):
    _, r_rows = read_csv(r_path, ["VirtualPlate", "PoolID", "RTag"])
    _, f_rows = read_csv(f_path, ["VirtualWell", "FTag"])
    r_by_plate, f_sets = {}, defaultdict(dict)
    pool_ids, f_set_ids = {}, {}
    r_keys, f_keys = set(), set()
    for row in r_rows:
        virtual = row["VirtualPlate"]
        pool, r_tag = row["PoolID"], row["RTag"]
        require(virtual in plates and pool and r_tag, f"Invalid R-tag assignment {row}")
        check_spelling(pool_ids, pool, "pool")
        require(virtual not in r_by_plate, f"Multiple R-tag assignments for {virtual}")
        register(r_keys, case_key(pool, r_tag), f"R tag {r_tag} repeats in pool {pool}")
        r_by_plate[virtual] = (pool, r_tag, row.get("FSet") or "default")
    for row in f_rows:
        f_set, f_tag = row.get("FSet") or "default", row["FTag"]
        check_spelling(f_set_ids, f_set, "F set")
        well = normalize_well(row["VirtualWell"])
        require(f_tag, f"Missing F tag for {f_set}/{well}")
        require(well not in f_sets[f_set], f"Multiple F tags at {f_set}/{well}")
        register(f_keys, case_key(f_set, f_tag), f"F tag {f_tag} repeats in F set {f_set}")
        f_sets[f_set][well] = f_tag
    for _, _, f_set in r_by_plate.values():
        require(len(f_sets[f_set]) == 96, f"F set {f_set} must map all 96 virtual wells")
    for (virtual, well), row in mapping.items():
        require(row["Status"] != "Control" or row["Sequence"],
                f"Set Sequence=Yes or No explicitly for control {virtual}/{well}")
        if row.get("Sequence") != "Yes":
            continue
        require(virtual in r_by_plate, f"Missing R-tag assignment for {virtual}")
        pool, r_tag, f_set = r_by_plate[virtual]
        row.update(PoolID=pool, RTag=r_tag, FSet=f_set, FTag=f_sets[f_set][well])


def full_plate_map(mapping, quadrants, physical_ids):
    for physical in physical_ids:
        for physical_row, row_name in enumerate(ROWS384):
            for physical_col in range(1, 25):
                quadrant = QUADRANTS[2 * (physical_row % 2) + (physical_col - 1) % 2]
                virtual = quadrants.get((physical, quadrant), "")
                well = f"{ROWS96[physical_row // 2]}{(physical_col + 1) // 2}" if virtual else ""
                entry = mapping.get((virtual, well), {})
                yield {
                    "VirtualPlate": virtual, "VirtualWell": well,
                    "Status": "Empty" if virtual else "Unassigned", **entry,
                    "Dest384Plate": physical, "Quadrant": quadrant,
                    "DestWell": f"{row_name}{physical_col}",
                }


def positive_volume(value):
    require(re.fullmatch(r"(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", value or ""),
            f"Specify a positive FCA volume in µL, got {value!r}")
    result = Decimal(value)
    require(result > 0, f"FCA volume must be greater than zero, got {value!r}")
    return format(result, "f")


def fca_jobs(plate_map, mapping, args):
    by_virtual = {(row["VirtualPlate"], row["VirtualWell"]): row for row in plate_map
                  if row.get("TransferMethod") == "FCA"}
    require(by_virtual, "FCA requested but no mapping rows are marked FCA")
    jobs = defaultdict(list)
    deck_to_plate, plate_to_deck = {}, {}
    for location in mapping:
        row = by_virtual.get(location)
        if not row:
            continue
        job = row.get("FcaJob") or "default"
        require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", job), f"Invalid FCA job name {job!r}")
        for side, plate_key, label_key in [("source", "SourcePlate", "SourceLabel"),
                                           ("destination", "Dest384Plate", "DestLabel")]:
            plate, label = row[plate_key], row.get(label_key, "")
            require(label, f"Missing {label_key} for {job}/{plate}")
            physical = (side, plate.casefold())
            require(deck_to_plate.setdefault((job, label.casefold()), physical) == physical,
                    f"Deck label {label} refers to different plates in FCA job {job}")
            require(plate_to_deck.setdefault((job, physical), label) == label,
                    f"Plate {plate} has inconsistent labels in FCA job {job}")
        volume = positive_volume(row.get("Volume_uL") or args.fca_volume)
        row.update(FcaJob=job, Volume_uL=volume)
        jobs[job].append({
            args.source_label_header: row["SourceLabel"],
            "SourceWell": well_number(row["SourceWell"], ROWS96, args.source_numbering),
            "DestLabel": row["DestLabel"],
            "DestWell": well_number(row["DestWell"], ROWS384, args.dest_numbering),
            "Volume": volume,
        })
    return jobs


def write_csv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    require(bool(args.r_tags) == bool(args.f_tags), "Supply both R- and F-tag files together")
    require(not args.fca or (args.source_numbering and args.dest_numbering),
            "FCA requires explicit source and destination numbering")
    plates, quadrants, physical_ids = read_placements(args.placements)
    mapping, metadata = read_mapping(args.mapping, plates)
    if args.r_tags:
        apply_tags(mapping, plates, args.r_tags, args.f_tags)
    plate_map = list(full_plate_map(mapping, quadrants, physical_ids))
    lookup = [row for row in plate_map if row.get("PoolID")]
    lookup_keys = {case_key(row["PoolID"], row["RTag"], row["FTag"]) for row in lookup}
    require(len(lookup_keys) == len(lookup), "Duplicate pool/R/F keys in sequencing lookup")
    jobs = fca_jobs(plate_map, mapping, args) if args.fca else {}
    args.out_dir.mkdir(parents=True)
    write_csv(args.out_dir / "plate-map.csv", WELL_FIELDS + DERIVED + OPTIONS + metadata, plate_map)
    if args.r_tags:
        write_csv(args.out_dir / "sequencing-lookup.csv", LOOKUP_FIELDS, lookup)
    for job, transfers in jobs.items():
        filename = "fca.csv" if len(jobs) == 1 else f"fca-{job}.csv"
        header = [args.source_label_header, "SourceWell", "DestLabel", "DestWell", "Volume"]
        write_csv(args.out_dir / filename, header, transfers)
    print(f"Physical positions: {len(plate_map)} | Sequencing keys: {len(lookup)} | "
          f"FCA transfers: {sum(map(len, jobs.values()))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mapping", "placements", "out-dir", "r-tags", "f-tags"):
        parser.add_argument(f"--{name}", type=Path, required=name in ("mapping", "placements", "out-dir"))
    parser.add_argument("--fca", action="store_true")
    parser.add_argument("--fca-volume")
    for name in ("source-numbering", "dest-numbering"):
        parser.add_argument(f"--{name}", choices=("column-major", "row-major"))
    parser.add_argument("--source-label-header", choices=("SourceLable", "SourceLabel"), default="SourceLable")
    try:
        run(parser.parse_args())
    except (ValueError, OSError, csv.Error) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
