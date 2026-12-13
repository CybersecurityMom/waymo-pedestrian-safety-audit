"""Rebuild the June 2026 audit with Python 3.9+."""
import csv
from math import isclose, isfinite
from pathlib import Path
import sys


def records(folder, prefix):
    path, = folder.glob(prefix + "*.csv")
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            yield line, row


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare(rows, outcome, partner, variants, count):
    found = {}
    for line, row in rows:
        if (row["Outcome"], row["County Name"], row["Conflict Partner Type Group"]) != (
                outcome, "All Locations (mileage blended)", partner):
            continue
        label = row["Benchmark Comparison"]
        require(label in variants and label not in found, f"Unexpected or duplicate row {line}")
        rate = float(row["Waymo IPMM"])
        human = float(row["Benchmark IPMM"])
        require(int(row["Waymo Count"]) == count and human > 0, f"Check row {line}")
        reduction = 100 * (1 - rate / human)
        key = "Waymo Percent Reduction"
        require(isclose(reduction, -100 * float(row[key])), f"Rate mismatch at {line}")
        low, high = [-100 * float(row[key + " CI " + end]) for end in ("Upper", "Lower")]
        require(low <= reduction <= high, f"Invalid interval at {line}")
        found[label] = reduction
        print(f"{line} | {variants[label]} | {count} | {rate:.6f} | {human:.6f} | "
              f"{reduction:.2f}% | {low:.2f}% to {high:.2f}%")
    require(found.keys() == variants.keys(), "Missing benchmark comparison")
    return found


def geography(rows):
    cells = {}
    for line, row in rows:
        if row["Outcome"] != "observed_any_injury" or row["county_name"] != "San Francisco":
            continue
        cell = row["S2 Cell"]
        require(row["state_name"] == "California" and cell and cell not in cells,
                f"Check geography at {line}")
        n, miles, weight = [float(row[k]) for k in (
            "Benchmark Crash Count", "HPMS Yearly Vehicle Miles Traveled", "Waymo RO Miles")]
        require(all(isfinite(v) and v >= 0 for v in (n, miles, weight)) and miles > 0,
                f"Invalid exposure or count at {line}")
        cells[cell] = (n, miles, weight, n / miles * 1e6, line)
    require(len(cells) == 134, "Check San Francisco coverage for this release")
    crashes, human, ro = [sum(v[i] for v in cells.values()) for i in range(3)]
    require(ro > 0, "Missing rider-only mileage")
    weighted = sum(v[2] * v[3] for v in cells.values())
    print(f"Across {len(cells)} cells: {crashes:.6f} / {human:.3f} × 1,000,000 = "
          f"{crashes / human * 1e6:.5f}")
    print(f"Weighted: {weighted:.5f} / {ro:.3f} = {weighted / ro:.5f}")
    print("\nCSV4 row | S2 cell | Benchmark crashes | Human miles | RO miles | Human rate")
    print("---|---|---:|---:|---:|---:")
    for cell, (n, miles, w, rate, line) in sorted(
            cells.items(), key=lambda item: -item[1][2])[:5]:
        print(f"{line} | {cell} | {n:.6f} | {miles:.2f} | {w:.2f} | {rate:.5f}")


def main(folder):
    rows = list(records(folder, "CSV3"))
    for title, outcome, partner, variants, count in [
        ("Pedestrian involvement, any injury", "Any Injury", "Pedestrian", {
            "Any-injury-reported": "Adjusted, dynamic",
            "Any-injury-reported (non-Dynamic)": "Adjusted, non-dynamic",
            "Any-injury-reported (Observed, Dynamic)": "Observed, dynamic",
            "Any-injury-reported (observed, non-Dynamic)": "Observed, non-dynamic"}, 7),
        ("Fatal crashes, all partners", "Any Fatal", "All Crashes", {
            "Any Fatal": "Non-dynamic", "Any Fatal (Dynamic)": "Dynamic"}, 2)]:
        print("##", title)
        print("\nCSV3 row | Human baseline | Waymo count | Waymo rate | Human rate | Reduction | 95% interval")
        print("---|---|---:|---:|---:|---:|---")
        results = compare(rows, outcome, partner, variants, count)
        if partner == "Pedestrian":
            print(f"\nSpread across specifications: {max(results.values()) - min(results.values()):.2f} percentage points.")
        print()
    print("## San Francisco, observed injury crashes across all partners\n")
    geography(records(folder, "CSV4"))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
