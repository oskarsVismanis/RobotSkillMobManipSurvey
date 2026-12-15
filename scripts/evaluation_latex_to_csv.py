
#!/usr/bin/env python3

import csv
import re
import sys
from pathlib import Path


MULTI_VALUE_SEP = " ; "


def strip_comments(text):
    return re.sub(r"(?<!\\)%.*", "", text)


def extract_cite_keys(cell):
    return re.findall(r"\\cite\{([^}]*)\}", cell)


def parse_evaluation_methods(tex_text):
    """
    Parse the evaluation-methods table.

    Returns:
        dict: citation_key -> list of evaluation methods
    """
    tex_text = strip_comments(tex_text)

    table_match = re.search(
        r"\\begin\{table\}.*?\\end\{table\}",
        tex_text,
        flags=re.DOTALL
    )

    if not table_match:
        raise ValueError("No table environment found.")

    table = table_match.group(0)

    tabular_match = re.search(
        r"\\begin\{tabular\*?\}",
        table
    )

    end_match = re.search(
        r"\\end\{tabular\*?\}",
        table
    )

    if not tabular_match or not end_match:
        raise ValueError("No tabular environment found.")

    body_start = table.find("}", tabular_match.end()) + 1
    body = table[body_start:end_match.start()]

    # Remove horizontal rules
    body = re.sub(r"\\(toprule|midrule|botrule|hline)", "", body)

    # Split into rows
    rows = re.split(r"\\\\", body)

    evaluation_lookup = {}

    for row in rows:
        row = row.strip()

        if not row or "&" not in row:
            continue

        # Split into method and reference columns
        method, references = row.split("&", 1)

        # Remove LaTeX formatting
        method = re.sub(r"\\textbf\{([^}]*)\}", r"\1", method)
        method = method.strip()

        if not method or method == "Evaluation method":
            continue

        citation_keys = extract_cite_keys(references)

        for key in citation_keys:
            methods = evaluation_lookup.setdefault(key, [])

            if method not in methods:
                methods.append(method)

    return evaluation_lookup


def add_evaluation_column(csv_path, tex_path, output_path):
    # Parse evaluation methods
    tex_text = Path(tex_path).read_text(encoding="utf-8")
    evaluation_lookup = parse_evaluation_methods(tex_text)

    # Read existing CSV
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames)

        if "citation_key" not in fieldnames:
            raise ValueError("CSV must contain a citation_key column.")

        rows = list(reader)

    # Add or update column
    if "evaluation methods" not in fieldnames:
        fieldnames.append("evaluation methods")

    for row in rows:
        key = row["citation_key"]

        methods = evaluation_lookup.get(key, [])

        row["evaluation methods"] = MULTI_VALUE_SEP.join(methods)

    # Write updated CSV
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    matched = sum(
        bool(row["evaluation methods"])
        for row in rows
    )

    print(f"Updated CSV: {output_path}")
    print(f"Evaluation methods found for {matched}/{len(rows)} papers")
    print(f"Unique citation keys in evaluation table: {len(evaluation_lookup)}")


def main():
    if len(sys.argv) != 4:
        print(
            "Usage: python add_evaluation_methods.py "
            "<existing.csv> <evaluation_methods.tex> <output.csv>"
        )
        sys.exit(1)

    add_evaluation_column(
        sys.argv[1],
        sys.argv[2],
        sys.argv[3]
    )


if __name__ == "__main__":
    main()
