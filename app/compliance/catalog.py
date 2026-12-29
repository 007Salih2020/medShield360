from pathlib import Path
import yaml


def frameworks(jurisdiction=None, business_line="hospital"):
    rows = yaml.safe_load(Path("controls/jurisdictions.yaml").read_text())
    jurisdictions = {jurisdiction, "GLOBAL"}
    if jurisdiction in {"DE", "ES", "FR"}:
        jurisdictions.add("EU")
    return [row for row in rows if (not jurisdiction or row["jurisdiction"] in jurisdictions)
            and business_line in row["business_lines"]]


def controls():
    return yaml.safe_load(Path("controls/catalog.yaml").read_text())
