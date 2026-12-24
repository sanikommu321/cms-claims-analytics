"""Reproducible analysis for CMS Physician & Other Practitioners data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


US_STATES_AND_DC = {
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
    "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming", "District of Columbia",
}


def load_frame(input_path: str | Path) -> pd.DataFrame:
    path = Path(input_path)
    return pd.read_json(path) if path.suffix.lower() == ".json" else pd.read_csv(path, low_memory=False)


def analyze(frame: pd.DataFrame) -> dict:
    required = {"Rndrng_Prvdr_Geo_Desc", "Rndrng_Prvdr_Geo_Lvl", "HCPCS_Cd", "HCPCS_Desc", "Tot_Srvcs", "Avg_Mdcr_Pymt_Amt"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Missing CMS columns: {missing}")
    work = frame.copy()
    for column in ("Tot_Srvcs", "Avg_Mdcr_Pymt_Amt"):
        work[column] = pd.to_numeric(work[column], errors="coerce").fillna(0.0)
    work["estimated_payment"] = work["Tot_Srvcs"] * work["Avg_Mdcr_Pymt_Amt"]
    national = work[work["Rndrng_Prvdr_Geo_Lvl"].eq("National")]
    top_procedures = (national.groupby(["HCPCS_Cd", "HCPCS_Desc"], as_index=False)
                      .agg(services=("Tot_Srvcs", "sum"), estimated_payment=("estimated_payment", "sum"))
                      .sort_values("estimated_payment", ascending=False).head(5))
    states = work[work["Rndrng_Prvdr_Geo_Desc"].isin(US_STATES_AND_DC)]
    state_summary = (states.groupby("Rndrng_Prvdr_Geo_Desc", as_index=False)
                     .agg(services=("Tot_Srvcs", "sum"), estimated_payment=("estimated_payment", "sum")))
    state_summary["weighted_payment_per_service"] = state_summary["estimated_payment"] / state_summary["services"]
    top_states = state_summary.sort_values("weighted_payment_per_service", ascending=False).head(5)

    def records(table: pd.DataFrame) -> list[dict]:
        return json.loads(table.to_json(orient="records"))

    return {
        "dataset_year": 2024,
        "row_count": int(len(work)),
        "national_row_count": int(len(national)),
        "top_procedures_by_estimated_payment": records(top_procedures),
        "top_states_by_weighted_payment_per_service": records(top_states),
        "definitions": {
            "estimated_payment": "Tot_Srvcs × Avg_Mdcr_Pymt_Amt; an analytical estimate, not a beneficiary bill.",
            "state_metric": "Σ estimated payment / Σ services for rows whose geography is one of the 50 states or DC.",
        },
    }


def write_chart(findings: dict, output_path: str | Path) -> None:
    rows = findings["top_procedures_by_estimated_payment"]
    width, height, left, right, top = 960, 440, 260, 40, 60
    plot_width, bar_height = width - left - right, 52
    max_value = max(row["estimated_payment"] for row in rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">', '<rect width="100%" height="100%" fill="#0b1220"/>', '<text x="40" y="34" fill="#f8fafc" font-family="Arial" font-size="22" font-weight="700">Top 5 procedures by estimated Medicare payment</text>', '<text x="40" y="54" fill="#94a3b8" font-family="Arial" font-size="12">CMS 2024 • national rows • services × average Medicare payment</text>']
    for index, row in enumerate(rows):
        y = top + index * (bar_height + 12)
        bar_width = plot_width * row["estimated_payment"] / max_value
        label = f'{row["HCPCS_Cd"]}  {row["HCPCS_Desc"][:38]}'
        value = f'${row["estimated_payment"] / 1_000_000_000:.2f}B'
        svg += [f'<text x="40" y="{y + 25}" fill="#e2e8f0" font-family="Arial" font-size="13">{label}</text>', f'<rect x="{left}" y="{y}" width="{bar_width:.1f}" height="{bar_height}" rx="6" fill="#22c55e"/>', f'<text x="{min(left + bar_width + 10, width - 90):.1f}" y="{y + 31}" fill="#f8fafc" font-family="Arial" font-size="14" font-weight="700">{value}</text>']
    svg += ['<text x="40" y="420" fill="#94a3b8" font-family="Arial" font-size="11">Source: Centers for Medicare & Medicaid Services public-use file</text>', '</svg>']
    Path(output_path).write_text("\n".join(svg), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="CMS JSON API response or CSV export")
    parser.add_argument("--output-dir", default="outputs")
    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    findings = analyze(load_frame(args.input))
    (output_dir / "findings.json").write_text(json.dumps(findings, indent=2), encoding="utf-8")
    write_chart(findings, output_dir / "top-procedures-by-payment.svg")
    print(json.dumps(findings, indent=2))


if __name__ == "__main__":
    main()
