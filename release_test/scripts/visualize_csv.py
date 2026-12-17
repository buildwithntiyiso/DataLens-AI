
import argparse
import re
import sys
from pathlib import Path

import matplotlib

# Use a non-interactive backend for agent environments.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


VERSION = "1.1.0"


def load_csv(file_path):
    """Load and validate a CSV file."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {path}"
        )

    if not path.is_file():
        raise ValueError(
            "The provided path is not a file."
        )

    if path.suffix.lower() != ".csv":
        raise ValueError(
            "Only CSV files are supported."
        )

    if path.stat().st_size == 0:
        raise ValueError(
            "The CSV file is empty."
        )

    last_error = None

    for encoding in ("utf-8", "latin-1"):
        try:
            df = pd.read_csv(
                path,
                encoding=encoding
            )

            if len(df.columns) == 0:
                raise ValueError(
                    "The CSV file contains no column headers."
                )

            return df

        except UnicodeDecodeError as error:
            last_error = error

        except pd.errors.EmptyDataError:
            raise ValueError(
                "The CSV file is empty or contains no readable data."
            )

    raise ValueError(
        f"Could not decode CSV file: {last_error}"
    )


def safe_filename(column_name):
    """Convert a column name into a safe filename."""

    name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        str(column_name)
    )

    return name.strip("_") or "column"


def is_identifier_column(column_name):
    """Avoid plotting common ID columns as measurements."""

    name = re.sub(
        r"[^a-zA-Z0-9]",
        "",
        str(column_name).lower()
    )

    return name == "id" or name.endswith("id")


def create_histograms(df, output_dir):
    """Generate histograms for numerical columns."""

    generated = []

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        if is_identifier_column(column):
            continue

        values = df[column].dropna()

        if values.empty:
            continue

        plt.figure(figsize=(9, 5))

        bins = min(
            20,
            max(5, int(len(values) ** 0.5))
        )

        plt.hist(
            values,
            bins=bins
        )

        plt.title(
            f"Distribution of {column}"
        )

        plt.xlabel(str(column))
        plt.ylabel("Frequency")

        plt.tight_layout()

        filename = (
            f"histogram_{safe_filename(column)}.png"
        )

        plt.savefig(
            output_dir / filename,
            dpi=150
        )

        plt.close()

        generated.append(filename)

    return generated


def create_bar_charts(df, output_dir, max_categories):
    """Generate bar charts for categorical columns."""

    generated = []

    # Explicit string selection avoids the Pandas4Warning.
    categorical_columns = df.select_dtypes(
        include=["str", "category", "bool"]
    ).columns

    for column in categorical_columns:

        values = df[column].dropna()

        if values.empty:
            continue

        counts = values.astype(str).value_counts()

        if len(counts) > max_categories:
            continue

        plt.figure(figsize=(9, 5))

        counts.plot(kind="bar")

        plt.title(
            f"Category Distribution: {column}"
        )

        plt.xlabel(str(column))
        plt.ylabel("Frequency")

        plt.xticks(
            rotation=45,
            ha="right"
        )

        plt.tight_layout()

        filename = (
            f"bar_{safe_filename(column)}.png"
        )

        plt.savefig(
            output_dir / filename,
            dpi=150
        )

        plt.close()

        generated.append(filename)

    return generated


def create_correlation_heatmap(df, output_dir):
    """Generate a correlation heatmap for numerical measurements."""

    numeric_columns = [
        column
        for column in df.select_dtypes(
            include="number"
        ).columns
        if not is_identifier_column(column)
    ]

    if len(numeric_columns) < 2:
        return None

    correlation = df[numeric_columns].corr()

    if correlation.isna().all().all():
        return None

    figure_size = max(
        7,
        len(numeric_columns) * 1.2
    )

    plt.figure(
        figsize=(figure_size, figure_size)
    )

    image = plt.imshow(
        correlation,
        cmap="coolwarm",
        vmin=-1,
        vmax=1
    )

    plt.colorbar(
        image,
        label="Correlation"
    )

    plt.xticks(
        range(len(numeric_columns)),
        numeric_columns,
        rotation=45,
        ha="right"
    )

    plt.yticks(
        range(len(numeric_columns)),
        numeric_columns
    )

    plt.title(
        "Numerical Correlation Heatmap"
    )

    plt.tight_layout()

    filename = "correlation_heatmap.png"

    plt.savefig(
        output_dir / filename,
        dpi=150
    )

    plt.close()

    return filename


def visualize_csv(
    file_path,
    output_dir=None,
    max_categories=15
):
    """Generate visualisations for a CSV dataset."""

    df = load_csv(file_path)

    if df.empty or len(df.columns) == 0:
        raise ValueError(
            "The CSV file contains no data."
        )

    if max_categories < 1:
        raise ValueError(
            "Maximum categories must be at least 1."
        )

    if output_dir is None:
        output_dir = Path("visualizations")
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    generated_files = []

    generated_files.extend(
        create_histograms(
            df,
            output_dir
        )
    )

    generated_files.extend(
        create_bar_charts(
            df,
            output_dir,
            max_categories
        )
    )

    heatmap = create_correlation_heatmap(
        df,
        output_dir
    )

    if heatmap:
        generated_files.append(heatmap)

    return {
        "version": VERSION,
        "dataset": str(file_path),
        "rows": len(df),
        "columns": len(df.columns),
        "output_directory": str(output_dir),
        "charts_generated": len(generated_files),
        "files": generated_files
    }


def main():

    parser = argparse.ArgumentParser(
        description="DataLens AI CSV Visualisation Engine"
    )

    parser.add_argument(
        "file",
        help="Path to the CSV dataset"
    )

    parser.add_argument(
        "--output-dir",
        default="visualizations",
        help="Directory for generated charts"
    )

    parser.add_argument(
        "--max-categories",
        type=int,
        default=15,
        help="Maximum categories allowed in a bar chart"
    )

    args = parser.parse_args()

    try:

        result = visualize_csv(
            args.file,
            args.output_dir,
            args.max_categories
        )

        print(
            "\nDataLens AI - Visualisation Results"
        )

        print("-----------------------------------")

        print(
            f"Version: {result['version']}"
        )

        print(
            f"Rows: {result['rows']}"
        )

        print(
            f"Columns: {result['columns']}"
        )

        print(
            f"Charts generated: {result['charts_generated']}"
        )

        print(
            f"Output directory: {result['output_directory']}"
        )

        if result["files"]:

            print("\nGenerated files:")

            for filename in result["files"]:
                print(f"- {filename}")

        else:
            print(
                "\nNo suitable charts could be generated."
            )

        print(
            "\nVisualisation completed successfully."
        )

    except (
        FileNotFoundError,
        ValueError,
        PermissionError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError
    ) as error:

        print(
            f"\nDataLens AI Error: {error}",
            file=sys.stderr
        )

        sys.exit(1)

    except Exception as error:

        print(
            f"\nUnexpected error: {error}",
            file=sys.stderr
        )

        sys.exit(1)


if __name__ == "__main__":
    main()
