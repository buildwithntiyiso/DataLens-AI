
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


VERSION = "1.2.0"
HIGH_UNIQUENESS_THRESHOLD = 0.90
MIN_RECORDS_FOR_UNIQUENESS_CHECK = 5
MAX_CATEGORY_VALUES = 10


def load_csv(file_path):
    """Load a CSV file using supported encoding fallbacks."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    last_error = None

    for encoding in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError as error:
            last_error = error

    raise ValueError(f"Could not decode CSV file: {last_error}")


def safe_number(value):
    """Convert NumPy and Pandas values into JSON-safe values."""

    if pd.isna(value):
        return None

    if isinstance(value, np.generic):
        return value.item()

    if isinstance(value, (int, float)):
        return value

    return value


def detect_potential_duplicates(df, matching_columns):
    """Identify potential duplicate records using selected columns."""

    missing_columns = [
        column for column in matching_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Matching columns not found: {missing_columns}"
        )

    if not matching_columns:
        return {
            "matching_columns": [],
            "potential_duplicate_groups": 0,
            "potential_duplicate_rows": 0,
            "groups": []
        }

    valid_mask = df[matching_columns].notna().all(axis=1)
    valid_df = df.loc[valid_mask]

    duplicate_mask = valid_df.duplicated(
        subset=matching_columns,
        keep=False
    )

    duplicate_records = valid_df.loc[duplicate_mask]

    groups = []

    if not duplicate_records.empty:
        grouped = duplicate_records.groupby(
            matching_columns,
            dropna=False,
            sort=False
        )

        for _, group in grouped:
            groups.append({
                "row_numbers": [
                    int(index) + 2 for index in group.index
                ],
                "matching_values": {
                    str(column): safe_number(group.iloc[0][column])
                    for column in matching_columns
                },
                "records_in_group": len(group)
            })

    return {
        "matching_columns": matching_columns,
        "potential_duplicate_groups": len(groups),
        "potential_duplicate_rows": len(duplicate_records),
        "groups": groups
    }


def profile_columns(df):
    """Generate detailed profiles for every dataset column."""

    profiles = {}

    for column in df.columns:
        series = df[column]
        non_missing = series.dropna()

        total_values = int(series.count())
        unique_values = int(series.nunique(dropna=True))

        uniqueness_ratio = (
            unique_values / total_values
            if total_values > 0 else 0
        )

        profile = {
            "data_type": str(series.dtype),
            "missing_values": int(series.isna().sum()),
            "unique_values": unique_values,
            "total_values": total_values,
            "uniqueness_ratio": round(uniqueness_ratio, 4),
            "high_uniqueness": (
                total_values >= MIN_RECORDS_FOR_UNIQUENESS_CHECK
                and uniqueness_ratio >= HIGH_UNIQUENESS_THRESHOLD
            )
        }

        # Numerical profiling
        if pd.api.types.is_numeric_dtype(series):
            if not non_missing.empty:
                minimum = safe_number(series.min())
                maximum = safe_number(series.max())

                profile["numeric_analysis"] = {
                    "minimum": minimum,
                    "maximum": maximum,
                    "range": safe_number(
                        series.max() - series.min()
                    )
                }

        # Text profiling
        elif (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            text_lengths = non_missing.astype(str).str.len()

            if not text_lengths.empty:
                profile["text_analysis"] = {
                    "minimum_length": int(text_lengths.min()),
                    "maximum_length": int(text_lengths.max()),
                    "average_length": round(
                        float(text_lengths.mean()), 2
                    )
                }

            # Categorical value distribution
            if unique_values <= MAX_CATEGORY_VALUES:
                counts = series.value_counts(dropna=True)

                profile["categorical_distribution"] = {
                    str(value): {
                        "count": int(count),
                        "percentage": round(
                            (count / total_values) * 100, 2
                        ) if total_values else 0
                    }
                    for value, count in counts.items()
                }

            else:
                counts = series.value_counts(dropna=True).head(
                    MAX_CATEGORY_VALUES
                )

                profile["categorical_distribution"] = {
                    str(value): {
                        "count": int(count),
                        "percentage": round(
                            (count / total_values) * 100, 2
                        ) if total_values else 0
                    }
                    for value, count in counts.items()
                }

                profile["other_categories_omitted"] = (
                    unique_values - len(counts)
                )

        profiles[str(column)] = profile

    return profiles


def analyze_csv(file_path, matching_columns=None):
    """Perform a complete DataLens AI data quality analysis."""

    df = load_csv(file_path)

    total_rows, total_columns = df.shape
    total_cells = total_rows * total_columns

    # Missing-value analysis
    missing_by_column = df.isnull().sum()
    total_missing = int(missing_by_column.sum())

    missing_percentage = (
        (total_missing / total_cells) * 100
        if total_cells > 0 else 0
    )

    missing_details = {}

    for column in df.columns:
        missing_count = int(missing_by_column[column])

        column_percentage = (
            (missing_count / total_rows) * 100
            if total_rows > 0 else 0
        )

        missing_details[str(column)] = {
            "missing_count": missing_count,
            "missing_percentage": round(column_percentage, 2)
        }

    # Exact duplicate analysis
    duplicate_count = int(df.duplicated().sum())

    duplicate_percentage = (
        (duplicate_count / total_rows) * 100
        if total_rows > 0 else 0
    )

    # Potential duplicate analysis
    potential_duplicates = detect_potential_duplicates(
        df,
        matching_columns or []
    )

    # Original DataLens scoring methodology
    quality_score = max(
        0,
        100 - missing_percentage - duplicate_percentage
    )

    # Numerical statistics
    numeric_df = df.select_dtypes(include="number")
    numerical_statistics = {}

    if not numeric_df.empty:
        statistics = numeric_df.describe()

        for column in numeric_df.columns:
            numerical_statistics[str(column)] = {
                statistic: safe_number(value)
                for statistic, value in statistics[column].items()
            }

    # Detailed column profiling
    column_profiles = profile_columns(df)

    # Final analysis results
    results = {
        "tool": "DataLens AI",
        "version": VERSION,
        "dataset": Path(file_path).name,

        "dataset_overview": {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "total_cells": total_cells
        },

        "data_quality": {
            "score": round(quality_score, 2),
            "missing_cells": total_missing,
            "missing_percentage": round(missing_percentage, 2),
            "duplicate_rows": duplicate_count,
            "duplicate_percentage": round(
                duplicate_percentage, 2
            ),
            "scoring_method": (
                "MAX(0, 100 - missing_percentage "
                "- duplicate_percentage)"
            ),
            "score_is_industry_standard": False
        },

        "missing_values_by_column": missing_details,

        "exact_duplicate_analysis": {
            "duplicate_rows": duplicate_count,
            "duplicate_percentage": round(
                duplicate_percentage, 2
            )
        },

        "potential_duplicate_analysis": potential_duplicates,

        "column_profiles": column_profiles,

        "numerical_statistics": numerical_statistics,

        "profiling_settings": {
            "high_uniqueness_threshold": (
                HIGH_UNIQUENESS_THRESHOLD
            ),
            "minimum_records_for_uniqueness_check": (
                MIN_RECORDS_FOR_UNIQUENESS_CHECK
            ),
            "maximum_category_values_displayed": (
                MAX_CATEGORY_VALUES
            )
        }
    }

    return results


def main():
    parser = argparse.ArgumentParser(
        description="DataLens AI CSV Data Quality Analyzer"
    )

    parser.add_argument(
        "file",
        help="Path to the CSV file to analyse"
    )

    parser.add_argument(
        "--output",
        help="Optional path for saving the JSON analysis report"
    )

    parser.add_argument(
        "--match-columns",
        nargs="+",
        default=[],
        help="Columns used to detect potential duplicates"
    )

    args = parser.parse_args()

    try:
        results = analyze_csv(
            args.file,
            matching_columns=args.match_columns
        )

        output = json.dumps(
            results,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            output_path.write_text(
                output,
                encoding="utf-8"
            )

            print(f"Analysis report saved: {output_path}")
        else:
            print(output)

    except (
        FileNotFoundError,
        ValueError,
        pd.errors.ParserError
    ) as error:
        print(f"DataLens AI Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
