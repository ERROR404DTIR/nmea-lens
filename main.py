#!/usr/bin/env python3
"""Offline NMEA 0183 log inspector. Standard library only."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

def parse_line(raw):
    line = raw.strip()
    if not line:
        return {"kind": "blank"}
    if not line.startswith("$") or "*" not in line:
        return {"kind": "invalid", "error": "missing '$' prefix or checksum separator"}
    body, checksum = line[1:].rsplit("*", 1)
    if not re.fullmatch(r"[0-9A-Fa-f]{2}", checksum):
        return {"kind": "invalid", "error": "checksum must be two hexadecimal digits"}
    actual = 0
    for char in body:
        actual ^= ord(char)
    fields = body.split(",")
    tag = fields[0]
    sentence = tag[-3:] if len(tag) >= 3 else tag
    talker = tag[:-3] if len(tag) >= 3 else ""
    return {
        "kind": "sentence",
        "talker": talker,
        "sentence": sentence,
        "checksum_ok": actual == int(checksum, 16),
        "fields": fields[1:],
        "raw": line,
    }

def coordinate(value, hemisphere, degree_digits):
    if not value or not hemisphere:
        return None
    number = float(value)
    degrees = int(number // 100) if degree_digits == 2 else int(number // 100)
    minutes = number - degrees * 100
    if not 0 <= minutes < 60:
        raise ValueError("minutes outside 0..60")
    result = degrees + minutes / 60
    if hemisphere in ("S", "W"):
        result = -result
    elif hemisphere not in ("N", "E"):
        raise ValueError("invalid hemisphere")
    limit = 90 if hemisphere in ("N", "S") else 180
    if result < -limit or result > limit:
        raise ValueError("coordinate outside valid range")
    return round(result, 7)

def analyze(lines):
    counts, talkers = Counter(), Counter()
    valid = invalid = checksum_fail = 0
    fixes = []
    for number, raw in enumerate(lines, 1):
        item = parse_line(raw)
        if item["kind"] == "blank":
            continue
        if item["kind"] == "invalid":
            invalid += 1
            continue
        valid += 1
        counts[item["sentence"]] += 1
        talkers[item["talker"]] += 1
        if not item["checksum_ok"]:
            checksum_fail += 1
        f = item["fields"]
        try:
            if item["sentence"] == "RMC" and len(f) >= 9 and f[1] == "A":
                fixes.append({"line": number, "time": f[0], "date": f[8],
                              "latitude": coordinate(f[2], f[3], 2),
                              "longitude": coordinate(f[4], f[5], 2),
                              "speed_knots": float(f[6]) if f[6] else None,
                              "course_deg": float(f[7]) if f[7] else None})
            elif item["sentence"] == "GGA" and len(f) >= 9 and f[5] not in ("", "0"):
                fixes.append({"line": number, "time": f[0],
                              "latitude": coordinate(f[1], f[2], 2),
                              "longitude": coordinate(f[3], f[4], 2),
                              "fix_quality": int(f[5]), "satellites": int(f[6] or 0),
                              "altitude_m": float(f[8]) if f[8] else None})
        except (ValueError, IndexError):
            invalid += 1
    return {"sentences": valid, "invalid_lines": invalid,
            "checksum_failures": checksum_fail, "by_type": dict(counts),
            "by_talker": dict(talkers), "fixes": fixes}

def main():
    parser = argparse.ArgumentParser(description="Inspect NMEA 0183 text logs offline.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()
    try:
        lines = args.file.read_text(encoding="ascii", errors="replace").splitlines()
    except OSError as exc:
        parser.error(str(exc))
    report = analyze(lines)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Sentences: {report['sentences']}  Invalid: {report['invalid_lines']}  Checksum failures: {report['checksum_failures']}")
        print("Sentence types:")
        for name, count in sorted(report["by_type"].items()):
            print(f"  {name}: {count}")
        print(f"GNSS fixes extracted: {len(report['fixes'])}")
        for fix in report["fixes"][:10]:
            print(f"  line {fix['line']}: {fix.get('latitude')}, {fix.get('longitude')}")
    return 1 if report["invalid_lines"] or report["checksum_failures"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
