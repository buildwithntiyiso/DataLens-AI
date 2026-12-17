
import argparse
import json
import subprocess
import sys
from pathlib import Path


VERSION = "1.1.0"

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"
REPORTS_DIR = BASE_DIR / "reports"
VISUALIZATIONS_DIR = BASE_DIR / "visualizations"


def run_script(script_name, arguments):
    """Run a DataLens AI component and detect failures."""

    script_path = SCRIPTS_DIR / script_name

    if not script_path.exists() or not script_path.is_file():
        raise FileNotFoundError(
            f"Required script not found: {script_path}"
        )

    command = [
        sys.executable,
        str(script_path),
        *[str(argument) for argument in arguments]
    ]

    print(f"\nRunning {script_name}...")
    print("-" * 50)

    try:
        result = subprocess.run(
            command,
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

    except OSError as error:
        raise RuntimeError(
            f"Could not execute {script_name}: {error}"
        ) from error

    if result.stdout:
        print(result.stdout)

    if result.returncode != 0:
        if result.stderr:
            print(result.stderr, file=sys.stderr)

        raise RuntimeError(
            f"{script_name} failed with exit code "
            f"{result.returncode}."
        )

    if result.stderr:
        print(result.stderr, file=sys.stderr)

    return result


def remove_old_file(file_path):
    """Remove an old output file to prevent stale results."""

    if file_path.exists():
        if not file_path.is_file():
            raise ValueError(
                f"Expected an output file but found another path: "
                f"{file_path}"
            )

        file_path.unlink()


def clear_old_visualizations():
    """Remove old PNG charts before generating new ones."""

    VISUALIZATIONS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    for image_file in VISUALIZATIONS_DIR.glob("*.png"):
        image_file.unlink()


def run_datalens(
    input_file,
    clean=False,
    drop_duplicates=False,
    trim_whitespace=False,
    standardize_missing=False,
    matching_columns=None
):
    """Run the complete DataLens AI pipeline safely."""

    input_path = Path(input_file)

    if not input_path.is_absolute():
        input_path = BASE_DIR / input_path

    input_path = input_path.resolve()

    # Validate the input dataset.
    if not input_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {input_path}"
        )

    if not input_path.is_file():
        raise ValueError(
            f"Dataset path is not a file: {input_path}"
        )

    if input_path.suffix.lower() != ".csv":
        raise ValueError("Input must be a CSV file.")

    if input_path.stat().st_size == 0:
        raise ValueError(
            "The CSV file is empty. Please provide a CSV file "
            "containing column headers and data."
        )

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    analysis_file = REPORTS_DIR / "analysis_results.json"
    report_file = REPORTS_DIR / "datalens_report.md"

    dataset_for_analysis = input_path

    print("=" * 55)
    print("             DATALENS AI")
    print("         CSV ANALYSIS PIPELINE")
    print("=" * 55)

    # Remove previous results before starting.
    remove_old_file(analysis_file)
    remove_old_file(report_file)

    # Step 1: Optional cleaning.
    if clean:
        cleaned_file = REPORTS_DIR / (
            f"{input_path.stem}_cleaned.csv"
        )

        remove_old_file(cleaned_file)

        cleaning_arguments = [
            str(input_path),
            "--output",
            str(cleaned_file)
        ]

        if drop_duplicates:
            cleaning_arguments.append("--drop-duplicates")

        if trim_whitespace:
            cleaning_arguments.append("--trim-whitespace")

        if standardize_missing:
            cleaning_arguments.append("--standardize-missing")

        run_script(
            "clean_csv.py",
            cleaning_arguments
        )

        if not cleaned_file.exists():
            raise RuntimeError(
                "Cleaning failed to create its output file."
            )

        if cleaned_file.stat().st_size == 0:
            raise RuntimeError(
                "Cleaning produced an empty CSV file."
            )

        dataset_for_analysis = cleaned_file

    # Step 2: CSV analysis.
    analysis_arguments = [
        str(dataset_for_analysis),
        "--output",
        str(analysis_file)
    ]

    if matching_columns:
        analysis_arguments.extend([
            "--match-columns",
            *matching_columns
        ])

    run_script(
        "analyze_csv.py",
        analysis_arguments
    )

    if not analysis_file.exists():
        raise RuntimeError(
            "Analysis failed to create its JSON output."
        )

    if analysis_file.stat().st_size == 0:
        raise RuntimeError(
            "Analysis produced an empty JSON file."
        )

    # Read and validate the new analysis results.
    try:
        with analysis_file.open(
            "r",
            encoding="utf-8"
        ) as file:
            analysis = json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        raise RuntimeError(
            f"Analysis output is invalid: {error}"
        ) from error

    overview = analysis.get("dataset_overview", {})
    quality = analysis.get("data_quality", {})

    if analysis.get("dataset") != dataset_for_analysis.name:
        raise RuntimeError(
            "Analysis output does not match the input dataset."
        )

    if overview.get("total_rows", 0) <= 0:
        raise RuntimeError(
            "The dataset contains no data rows to analyse."
        )

    if overview.get("total_columns", 0) <= 0:
        raise RuntimeError(
            "The dataset contains no columns to analyse."
        )

    if "score" not in quality:
        raise RuntimeError(
            "Analysis output is missing its data quality score."
        )

    # Step 3: Markdown report generation.
    run_script(
        "generate_report.py",
        [
            str(analysis_file),
            "--output",
            str(report_file)
        ]
    )

    if not report_file.exists():
        raise RuntimeError(
            "Report generation failed to create its output."
        )

    if report_file.stat().st_size == 0:
        raise RuntimeError(
            "Report generation produced an empty report."
        )

    # Step 4: Visualisation.
    clear_old_visualizations()

    visualization_result = run_script(
        "visualize_csv.py",
        [
            str(dataset_for_analysis),
            "--output-dir",
            str(VISUALIZATIONS_DIR)
        ]
    )

    # The visualizer must explicitly confirm completion.
    if "Visualisation completed successfully." not in (
        visualization_result.stdout
    ):
        raise RuntimeError(
            "Visualisation did not confirm successful completion."
        )

    # Step 5: Final success summary.
    summary = {
        "status": "success",
        "version": VERSION,
        "dataset": str(dataset_for_analysis),
        "rows": overview["total_rows"],
        "columns": overview["total_columns"],
        "data_quality_score": quality["score"],
        "analysis_file": str(analysis_file),
        "report_file": str(report_file),
        "visualizations_directory": str(VISUALIZATIONS_DIR)
    }

    print("\n" + "=" * 55)
    print("         DATALENS AI - COMPLETE")
    print("=" * 55)
    print(json.dumps(summary, indent=4))

    return summary


def main():
    parser = argparse.ArgumentParser(
        description="Run the complete DataLens AI pipeline."
    )

    parser.add_argument(
        "file",
        help="CSV dataset to analyse"
    )

    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean the dataset before analysis"
    )

    parser.add_argument(
        "--drop-duplicates",
        action="store_true",
        help="Remove exact duplicate rows"
    )

    parser.add_argument(
        "--trim-whitespace",
        action="store_true",
        help="Trim surrounding whitespace"
    )

    parser.add_argument(
        "--standardize-missing",
        action="store_true",
        help="Standardise common missing-value markers"
    )

    parser.add_argument(
        "--match-columns",
        nargs="+",
        help="Columns used to identify potential duplicates"
    )

    args = parser.parse_args()

    if not args.clean and any([
        args.drop_duplicates,
        args.trim_whitespace,
        args.standardize_missing
    ]):
        parser.error(
            "Cleaning options require the --clean argument."
        )

    try:
        run_datalens(
            args.file,
            clean=args.clean,
            drop_duplicates=args.drop_duplicates,
            trim_whitespace=args.trim_whitespace,
            standardize_missing=args.standardize_missing,
            matching_columns=args.match_columns
        )

    except (
        FileNotFoundError,
        ValueError,
        RuntimeError,
        PermissionError,
        json.JSONDecodeError,
        OSError
    ) as error:
        print(
            f"\nDataLens AI Error: {error}",
            file=sys.stderr
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
