"""Project-scoped brand context and canonical advertising CSV analysis."""
import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys
import uuid

OPTIONAL = ("impressions", "clicks", "leads", "purchases", "revenue")
COUNTS = set(OPTIONAL) - {"revenue"}
COLUMNS = {"campaign", "currency", "spend", "date", *OPTIONAL}


def project_folder(project):
    root = Path(project).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project must be a directory")
    folder = root / ".marketing-studio"
    if not folder.resolve().is_relative_to(root):
        raise ValueError("Brand directory must stay inside the selected project")
    return folder


def exclusive_json(path, value):
    data = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    with path.open("x", encoding="utf-8") as output:
        output.write(data + "\n")


def currency_code(value):
    if len(value) != 3 or not value.isascii() or not value.isalpha() or value != value.upper():
        raise ValueError("Currency must be an uppercase 3-letter code")
    return value


def init_brand(project, brand, currency):
    if not brand.strip():
        raise ValueError("Brand name is required")
    currency_code(currency)
    folder = project_folder(project)
    folder.mkdir(exist_ok=True)
    profile = {
        "schema_version": 1, "brand_name": brand.strip(), "currency": currency,
        "offer": None, "audience": None, "region": None, "language": "vi",
        "website": None, "targets": {}, "confirmed_facts": [], "open_questions": []
    }
    exclusive_json(folder / "brand.json", profile)
    return profile


def read_brand(project):
    folder = project_folder(project)
    profile_path = folder / "brand.json"
    if not profile_path.resolve().is_relative_to(folder.resolve()):
        raise ValueError("Profile file must stay inside the selected brand directory")
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    if profile.get("schema_version") != 1 or not profile.get("brand_name"):
        raise ValueError("Unsupported or invalid brand profile")
    currency_code(profile["currency"])
    return profile


def number(value, field, line):
    if value is None or not value.strip():
        return None
    try:
        parsed = Decimal(value.strip())
    except InvalidOperation:
        raise ValueError(f"Row {line}: invalid {field}") from None
    if not parsed.is_finite() or parsed < 0:
        raise ValueError(f"Row {line}: {field} must be finite and nonnegative")
    if field in COUNTS and parsed != parsed.to_integral_value():
        raise ValueError(f"Row {line}: {field} must be an integer")
    return parsed


def read_rows(path, currency):
    rows = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError("Duplicate CSV column names")
        if not {"campaign", "currency", "spend"}.issubset(headers):
            raise ValueError("Required CSV columns: campaign,currency,spend")
        if set(headers) - COLUMNS:
            raise ValueError("Unexpected columns; map the export to the canonical format first")
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Row {line}: column count mismatch")
            campaign = row["campaign"].strip()
            if not campaign:
                raise ValueError(f"Row {line}: campaign is empty")
            if row["currency"].strip() != currency:
                raise ValueError(f"Row {line}: currency does not match brand profile")
            stamp = row.get("date", "").strip()
            if stamp:
                date.fromisoformat(stamp)
            identity = (campaign, stamp)
            if identity in seen:
                raise ValueError(f"Row {line}: duplicate campaign/date")
            seen.add(identity)
            parsed = {field: number(row.get(field), field, line) for field in ("spend", *OPTIONAL)}
            if parsed["spend"] is None:
                raise ValueError(f"Row {line}: spend is required")
            rows.append({"campaign": campaign, "date": stamp or None, **parsed})
    if not rows:
        raise ValueError("CSV contains no data")
    return rows


def as_json_number(value):
    if value is None:
        return None
    return float(value)


def aggregate(rows):
    totals = {}
    missing = {}
    for field in ("spend", *OPTIONAL):
        missing[field] = sum(row[field] is None for row in rows)
        totals[field] = None if missing[field] else sum((row[field] for row in rows), Decimal(0))
    def ratio(numerator, denominator, multiplier=1):
        a, b = totals[numerator], totals[denominator]
        return None if a is None or b is None or b == 0 else as_json_number(a / b * multiplier)
    return {
        "rows": len(rows),
        "totals": {field: as_json_number(value) for field, value in totals.items()},
        "missing_rows": missing,
        "metrics": {
            "ctr_percent": ratio("clicks", "impressions", 100),
            "cpc": ratio("spend", "clicks"), "cpm": ratio("spend", "impressions", 1000),
            "cpl": ratio("spend", "leads"), "purchase_cpa": ratio("spend", "purchases"),
            "roas": ratio("revenue", "spend")
        }
    }


def analyze(project, csv_path, save=False, currency=None, brand_name=None):
    folder = project_folder(project)
    if (folder / "brand.json").exists() or (folder / "brand.json").is_symlink():
        brand = read_brand(project)
        if currency is not None and currency != brand["currency"]:
            raise ValueError("Currency override does not match saved brand")
        if brand_name is not None and brand_name != brand["brand_name"]:
            raise ValueError("Brand override does not match saved brand")
    else:
        if currency is None:
            raise ValueError("No saved profile. Supply --currency for read-only CSV analysis.")
        brand = {"currency": currency_code(currency), "brand_name": brand_name}
    rows = read_rows(csv_path, brand["currency"])
    campaigns = {}
    for row in rows:
        campaigns.setdefault(row["campaign"], []).append(row)
    dates = [row["date"] for row in rows if row["date"]]
    report = {
        "schema_version": 1, "brand_name": brand["brand_name"], "currency": brand["currency"],
        "source": str(Path(csv_path).resolve()), "input_rows": len(rows),
        "date_range": {"from": min(dates), "until": max(dates)} if dates else None,
        "overall": aggregate(rows),
        "campaigns": {name: aggregate(group) for name, group in sorted(campaigns.items())},
        "warnings": [
            "Ratios use sums; unknown measures and zero denominators return null.",
            "Only the supplied export was analyzed; timezone and attribution are not verified.",
            "Revenue is the supplied attributed revenue, not verified incremental revenue."
        ]
    }
    if len(dates) != len(rows):
        report["warnings"].append("Some or all rows lack a date; date coverage is incomplete.")
    if save:
        folder = project_folder(project)
        folder.mkdir(exist_ok=True)
        directory = folder / "reports"
        if not directory.resolve().is_relative_to(folder.resolve()):
            raise ValueError("Report directory must stay inside the brand directory")
        directory.mkdir(exist_ok=True)
        target = directory / f"report-{uuid.uuid4().hex}.json"
        exclusive_json(target, report)
        report["saved_to"] = str(target)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("--project", required=True)
    init.add_argument("--brand", required=True)
    init.add_argument("--currency", required=True)
    context = commands.add_parser("context")
    context.add_argument("--project", required=True)
    audit = commands.add_parser("analyze")
    audit.add_argument("--project", required=True)
    audit.add_argument("--csv", required=True)
    audit.add_argument("--save", action="store_true")
    audit.add_argument("--currency")
    audit.add_argument("--brand")
    args = parser.parse_args()
    try:
        if args.command == "init":
            result = init_brand(args.project, args.brand, args.currency)
        elif args.command == "context":
            result = read_brand(args.project)
        else:
            result = analyze(args.project, args.csv, args.save, args.currency, args.brand)
        output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    except (OSError, ValueError, KeyError, OverflowError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
