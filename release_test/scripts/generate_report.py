
import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime


VERSION = "2.1.0"


def load_analysis(file_path):
    """Load and validate analysis results from a JSON file."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Analysis file not found: {file_path}"
        )

    if not path.is_file():
        raise ValueError(
            "The analysis path must be a file."
        )

    if path.suffix.lower() != ".json":
        raise ValueError(
            "Only JSON analysis files are supported."
        )

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(
            "Analysis JSON must contain an object."
        )

    return data


def get_value(data, section, key, default=0):
    """Safely retrieve a value from a nested section."""

    nested = data.get(section, {})

    if isinstance(nested, dict):
        return nested.get(key, default)

    return default


def get_overview(analysis):
    """Support both old and new analysis structures."""

    overview = analysis.get("dataset_overview", {})

    if not isinstance(overview, dict):
        overview = {}

    return {
        "total_rows": overview.get(
            "total_rows",
            analysis.get("total_rows", 0)
        ),
        "total_columns": overview.get(
            "total_columns",
            analysis.get("total_columns", 0)
        ),
        "total_cells": overview.get(
            "total_cells",
            analysis.get("total_cells", 0)
        )
    }


def get_quality(analysis):
    """Retrieve data quality metrics from either schema."""

    quality = analysis.get("data_quality", {})

    if not isinstance(quality, dict):
        quality = {}

    return {
        "score": quality.get(
            "score",
            analysis.get("score", 0)
        ),
        "missing_cells": quality.get(
            "missing_cells",
            analysis.get("missing_cells", 0)
        ),
        "missing_percentage": quality.get(
            "missing_percentage",
            analysis.get("missing_percentage", 0)
        ),
        "duplicate_rows": quality.get(
            "duplicate_rows",
            analysis.get("duplicate_rows", 0)
        ),
        "duplicate_percentage": quality.get(
            "duplicate_percentage",
            analysis.get("duplicate_percentage", 0)
        ),
        "scoring_method": quality.get(
            "scoring_method",
            "Not specified"
        )
    }


def get_missing_columns(analysis):
    """Normalise missing-value information."""

    result = analysis.get("missing_values_by_column")

    if result is None:
        result = analysis.get("missing_by_column", {})

    if not isinstance(result, dict):
        return {}

    normalised = {}

    for column, values in result.items():

        if isinstance(values, dict):
            normalised[column] = {
                "missing_count": values.get(
                    "missing_count",
                    values.get("missing_values", 0)
                ),
                "missing_percentage": values.get(
                    "missing_percentage",
                    0
                )
            }

        else:
            normalised[column] = {
                "missing_count": values,
                "missing_percentage": 0
            }

    return normalised


def get_duplicate_details(analysis):
    """Retrieve exact and potential duplicate information."""

    exact = analysis.get(
        "exact_duplicate_analysis",
        {}
    )

    if not isinstance(exact, dict):
        exact = {}

    quality = analysis.get("data_quality", {})

    if not isinstance(quality, dict):
        quality = {}

    potential = analysis.get(
        "potential_duplicate_analysis",
        {}
    )

    if not isinstance(potential, dict):
        potential = {}

    return {
        "exact_count": exact.get(
            "duplicate_rows",
            quality.get(
                "duplicate_rows",
                analysis.get("duplicate_rows", 0)
            )
        ),
        "exact_percentage": exact.get(
            "duplicate_percentage",
            quality.get(
                "duplicate_percentage",
                analysis.get("duplicate_percentage", 0)
            )
        ),
        "potential": potential
    }


def get_potential_groups(potential):
    """Return potential duplicate groups safely."""

    if not isinstance(potential, dict):
        return []

    groups = potential.get(
        "groups",
        potential.get("duplicate_groups", [])
    )

    if isinstance(groups, list):
        return groups

    return []


def is_identifier_candidate(column_name):
    """
    Identify columns whose names suggest an identifier.

    High uniqueness alone is not enough to classify
    a column as an identifier.
    """

    name = re.sub(
        r"[^a-z0-9]",
        "",
        str(column_name).lower()
    )

    identifier_patterns = (
        "id",
        "identifier",
        "code",
        "key",
        "reference",
        "ref"
    )

    return (
        name in identifier_patterns
        or name.endswith("id")
        or name.endswith("identifier")
        or name.endswith("code")
        or name.endswith("key")
        or name.endswith("reference")
        or name.endswith("ref")
        or name.startswith("id")
    )


def generate_recommendations(analysis):
    """Generate recommendations from available findings."""

    recommendations = []

    overview = get_overview(analysis)
    quality = get_quality(analysis)
    duplicates = get_duplicate_details(analysis)

    # Missing-value recommendations.
    if quality["missing_percentage"] > 0:
        recommendations.append(
            "Review missing values and determine appropriate "
            "handling methods before using the dataset."
        )
    else:
        recommendations.append(
            "No missing values detected. Continue monitoring "
            "data completeness."
        )

    # Exact duplicate recommendations.
    if duplicates["exact_count"] > 0:
        recommendations.append(
            "Investigate exact duplicate rows and remove only "
            "records confirmed to be duplicates."
        )
    else:
        recommendations.append(
            "No exact duplicate rows detected."
        )

    # Potential duplicate recommendations.
    potential = duplicates["potential"]
    groups = get_potential_groups(potential)

    if groups:
        recommendations.append(
            f"{len(groups)} potential duplicate group(s) detected. "
            "Review matching records manually because matching "
            "values do not automatically prove that records "
            "represent the same entity."
        )

    # Identifier recommendations.
    profiles = analysis.get("column_profiles", {})

    if isinstance(profiles, dict):

        for column, profile in profiles.items():

            if not isinstance(profile, dict):
                continue

            high_uniqueness = profile.get(
                "high_uniqueness",
                False
            )

            if (
                high_uniqueness is True
                and is_identifier_candidate(column)
            ):
                recommendations.append(
                    f"Column '{column}' has high uniqueness and "
                    "a name suggesting an identifier. Confirm "
                    "whether it is intended to function as "
                    "a unique identifier."
                )

    # Empty dataset recommendation.
    if overview["total_rows"] == 0:
        recommendations.append(
            "The dataset is empty. Add valid records before "
            "performing further analysis."
        )

    return recommendations


def generate_report(analysis, output_file):
    """Generate a professional Markdown report."""

    overview = get_overview(analysis)
    quality = get_quality(analysis)
    missing_columns = get_missing_columns(analysis)
    duplicates = get_duplicate_details(analysis)

    report = []

    # --------------------------------------------------
    # REPORT HEADER
    # --------------------------------------------------

    report.append("# DataLens AI - Data Quality Report")
    report.append("")

    report.append(f"Report version: {VERSION}")

    report.append(
        f"Analysis version: {analysis.get('version', 'Unknown')}"
    )

    report.append(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    report.append("")

    # --------------------------------------------------
    # 1. DATASET OVERVIEW
    # --------------------------------------------------

    report.append("## 1. Dataset Overview")
    report.append("")

    report.append(
        f"- Dataset: {analysis.get('dataset', 'Unknown')}"
    )

    report.append(
        f"- Total rows: {overview['total_rows']}"
    )

    report.append(
        f"- Total columns: {overview['total_columns']}"
    )

    report.append(
        f"- Total cells: {overview['total_cells']}"
    )

    report.append("")

    # --------------------------------------------------
    # 2. DATA QUALITY SCORE
    # --------------------------------------------------

    report.append("## 2. Data Quality Score")
    report.append("")

    report.append(
        f"**DataLens Score: {quality['score']:.2f}%**"
    )

    report.append(
        f"- Scoring method: {quality['scoring_method']}"
    )

    report.append("")

    report.append(
        "Note: The DataLens score is a project-defined metric, "
        "not an industry-standard certification."
    )

    report.append("")

    # --------------------------------------------------
    # 3. MISSING VALUES
    # --------------------------------------------------

    report.append("## 3. Missing Values")
    report.append("")

    report.append(
        f"- Missing cells: {quality['missing_cells']}"
    )

    report.append(
        f"- Missing percentage: "
        f"{quality['missing_percentage']:.2f}%"
    )

    report.append("")

    report.append("### Missing Values by Column")
    report.append("")

    if missing_columns:

        report.append(
            "| Column | Missing Values | Missing % |"
        )

        report.append("|---|---:|---:|")

        for column, values in missing_columns.items():

            report.append(
                f"| {column} | "
                f"{values['missing_count']} | "
                f"{values['missing_percentage']:.2f}% |"
            )

    else:
        report.append(
            "No column-level missing-value information available."
        )

    report.append("")

    # --------------------------------------------------
    # 4. DUPLICATE ANALYSIS
    # --------------------------------------------------

    report.append("## 4. Duplicate Analysis")
    report.append("")

    report.append(
        f"- Exact duplicate rows: {duplicates['exact_count']}"
    )

    report.append(
        f"- Exact duplicate percentage: "
        f"{duplicates['exact_percentage']:.2f}%"
    )

    potential = duplicates["potential"]
    groups = get_potential_groups(potential)

    report.append("")
    report.append("### Potential Duplicate Records")
    report.append("")

    if groups:

        matching_columns = potential.get(
            "matching_columns",
            []
        )

        if matching_columns:
            report.append(
                f"- Matching columns: "
                f"{', '.join(str(col) for col in matching_columns)}"
            )

        report.append(
            f"- Potential duplicate groups: {len(groups)}"
        )

        for number, group in enumerate(groups, start=1):

            if not isinstance(group, dict):
                report.append(
                    f"- Group {number}: {group}"
                )
                continue

            report.append(
                f"#### Group {number}"
            )

            row_numbers = group.get(
                "row_numbers",
                []
            )

            if row_numbers:
                report.append(
                    f"- CSV row numbers: {', '.join(map(str, row_numbers))}"
                )

            report.append(
                f"- Records in group: "
                f"{group.get('records_in_group', len(row_numbers))}"
            )

            matching_values = group.get(
                "matching_values",
                {}
            )

            if isinstance(matching_values, dict):

                report.append("- Matching values:")

                for column, value in matching_values.items():
                    report.append(
                        f"  - {column}: {value}"
                    )

            report.append("")

    else:
        report.append(
            "No potential duplicate groups were reported."
        )

    report.append("")

    # --------------------------------------------------
    # 5. NUMERICAL STATISTICS
    # --------------------------------------------------

    report.append("## 5. Numerical Statistics")
    report.append("")

    statistics = analysis.get(
        "numerical_statistics",
        {}
    )

    if isinstance(statistics, dict) and statistics:

        for column, values in statistics.items():

            report.append(f"### {column}")
            report.append("")

            if isinstance(values, dict):

                for statistic, value in values.items():

                    if isinstance(value, (int, float)):
                        report.append(
                            f"- {statistic}: {value:.2f}"
                        )
                    else:
                        report.append(
                            f"- {statistic}: {value}"
                        )

            report.append("")

    else:
        report.append(
            "No numerical statistics available."
        )
        report.append("")

    # --------------------------------------------------
    # 6. COLUMN PROFILES
    # --------------------------------------------------

    report.append("## 6. Column Profiles")
    report.append("")

    profiles = analysis.get(
        "column_profiles",
        {}
    )

    if isinstance(profiles, dict) and profiles:

        for column, profile in profiles.items():

            report.append(f"### {column}")
            report.append("")

            if isinstance(profile, dict):

                for key, value in profile.items():

                    if isinstance(value, float):
                        report.append(
                            f"- {key}: {value:.2f}"
                        )
                    else:
                        report.append(
                            f"- {key}: {value}"
                        )

            report.append("")

    else:
        report.append(
            "No detailed column profiles available."
        )
        report.append("")

    # --------------------------------------------------
    # 7. RECOMMENDATIONS
    # --------------------------------------------------

    report.append("## 7. Recommendations")
    report.append("")

    recommendations = generate_recommendations(
        analysis
    )

    for recommendation in recommendations:
        report.append(
            f"- {recommendation}"
        )

    report.append("")
    report.append("---")
    report.append("Report generated by DataLens AI.")

    # --------------------------------------------------
    # SAVE REPORT
    # --------------------------------------------------

    output_path = Path(output_file)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    return {
        "status": "success",
        "report_version": VERSION,
        "report_file": str(output_path),
        "recommendations_count": len(recommendations)
    }


def main():

    parser = argparse.ArgumentParser(
        description="Generate a DataLens AI data quality report."
    )

    parser.add_argument(
        "input",
        help="Path to the JSON analysis results"
    )

    parser.add_argument(
        "--output",
        default="reports/datalens_report.md",
        help="Path for the generated Markdown report"
    )

    args = parser.parse_args()

    try:

        analysis = load_analysis(args.input)

        result = generate_report(
            analysis,
            args.output
        )

        print(
            json.dumps(result, indent=4)
        )

    except (
        FileNotFoundError,
        json.JSONDecodeError,
        ValueError,
        PermissionError,
        OSError
    ) as error:

        print(
            json.dumps({
                "status": "error",
                "message": str(error)
            }, indent=4),
            file=sys.stderr
        )

        sys.exit(1)


if __name__ == "__main__":
    main()
