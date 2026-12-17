
import argparse
import json
from pathlib import Path

import pandas as pd


def load_csv(file_path):
    """Load a CSV file safely."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    try:
        return pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin-1")


def clean_csv(
    input_file,
    output_file,
    drop_duplicates=False,
    trim_whitespace=False,
    standardize_missing=False
):
    """Clean a CSV file using only explicitly selected operations."""

    df = load_csv(input_file)

    original_rows = len(df)
    original_missing = int(df.isna().sum().sum())

    changes = {
        "duplicates_removed": 0,
        "whitespace_values_trimmed": 0,
        "blank_values_standardized": 0
    }

    # Remove exact duplicate rows only when requested.
    if drop_duplicates:
        duplicate_count = int(df.duplicated().sum())
        df = df.drop_duplicates()
        changes["duplicates_removed"] = duplicate_count

    # Remove leading and trailing spaces from text values.
    if trim_whitespace:
        for column in df.select_dtypes(include=["object", "string"]).columns:
            before = df[column].copy()
            df[column] = df[column].apply(
                lambda value: value.strip()
                if isinstance(value, str)
                else value
            )
            changes["whitespace_values_trimmed"] += int(
                (before != df[column]).sum()
            )

    # Convert empty or whitespace-only strings into missing values.
    if standardize_missing:
        for column in df.select_dtypes(include=["object", "string"]).columns:
            blank_mask = df[column].apply(
                lambda value: isinstance(value, str) and value.strip() == ""
            )

            changes["blank_values_standardized"] += int(blank_mask.sum())
            df.loc[blank_mask, column] = pd.NA

    output_path = Path(output_file)

    if output_path.resolve() == Path(input_file).resolve():
        raise ValueError(
            "Output file must be different from the original input file."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    final_missing = int(df.isna().sum().sum())

    return {
        "input_file": str(input_file),
        "output_file": str(output_path),
        "original_rows": original_rows,
        "final_rows": len(df),
        "rows_removed": original_rows - len(df),
        "original_missing_cells": original_missing,
        "final_missing_cells": final_missing,
        "changes": changes,
        "status": "success"
    }


def main():
    parser = argparse.ArgumentParser(
        description="Safely clean CSV files using selected operations."
    )

    parser.add_argument("input", help="Path to the original CSV file")
    parser.add_argument(
        "--output",
        required=True,
        help="Path for the cleaned CSV file"
    )
    parser.add_argument(
        "--drop-duplicates",
        action="store_true",
        help="Remove exact duplicate rows"
    )
    parser.add_argument(
        "--trim-whitespace",
        action="store_true",
        help="Trim leading and trailing spaces from text values"
    )
    parser.add_argument(
        "--standardize-missing",
        action="store_true",
        help="Convert blank text values into missing values"
    )

    args = parser.parse_args()

    try:
        result = clean_csv(
            input_file=args.input,
            output_file=args.output,
            drop_duplicates=args.drop_duplicates,
            trim_whitespace=args.trim_whitespace,
            standardize_missing=args.standardize_missing
        )

        print(json.dumps(result, indent=4))

    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        print(json.dumps({
            "status": "error",
            "message": str(error)
        }, indent=4))


if __name__ == "__main__":
    main()
