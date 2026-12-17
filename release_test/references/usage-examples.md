
# DataLens AI - Usage Examples

Version: 1.0

## 1. Overview

This guide explains how to install, run, and use DataLens AI.

DataLens AI provides Python scripts for:

- CSV data-quality analysis.
- Missing-value detection.
- Exact duplicate detection.
- Potential duplicate detection.
- Column profiling.
- Numerical statistics.
- CSV cleaning.
- Markdown report generation.
- Data visualization.
- Automated analysis workflows.

Run commands from the DataLens AI project root.

## 2. Project Requirements

Required software:

- Python 3.10 or a compatible supported version.
- pandas.
- numpy.
- matplotlib.

Install the dependencies:

    pip install -r requirements.txt

Check the Python installation:

    python --version

## 3. Basic CSV Analysis

Use the analyzer to inspect a CSV dataset.

Command:

    python scripts/analyze_csv.py examples/sample_data.csv

This performs the analysis and displays the resulting JSON data.

To save the analysis results:

    python scripts/analyze_csv.py examples/sample_data.csv --output reports/analysis_results.json

The output includes:

- Dataset overview.
- Missing-value analysis.
- Exact duplicate analysis.
- Potential duplicate analysis.
- Column profiles.
- Numerical statistics.
- Data-quality score.

## 4. Potential Duplicate Detection

Potential duplicates can be identified using selected matching columns.

Example:

    python scripts/analyze_csv.py examples/sample_data.csv --match-columns Name City --output reports/analysis_results.json

This identifies records that share matching values in both Name and City.

The results include:

- Matching columns.
- Number of potential duplicate groups.
- Number of records involved.
- Matching values.
- CSV row numbers.

Potential duplicates require human review.

They are not automatically removed.

## 5. CSV Cleaning

Use the cleaning script to create a separate cleaned dataset.

Example:

    python scripts/clean_csv.py examples/messy_data.csv --output reports/cleaned_data.csv --drop-duplicates --trim-whitespace --standardize-missing

Available cleaning options:

### Remove exact duplicates

    --drop-duplicates

Removes exact duplicate rows.

### Trim whitespace

    --trim-whitespace

Removes leading and trailing spaces from text values.

### Standardise blank values

    --standardize-missing

Converts blank or whitespace-only text values into missing values.

Important:

- Cleaning operations are optional.
- Only selected operations are performed.
- The original input file is preserved.
- The cleaned dataset is saved separately.
- Missing values are not automatically filled.

The cleaner reports the number of rows before and after cleaning and the changes performed.

## 6. Generate a Markdown Report

The report generator uses an existing JSON analysis file.

Example:

    python scripts/generate_report.py reports/analysis_results.json

By default, the report is saved to:

    reports/datalens_report.md

To specify a different output:

    python scripts/generate_report.py reports/analysis_results.json --output reports/custom_report.md

The report includes data-quality findings and recommendations based on the analysis results.

## 7. Generate Visualizations

Use the visualization engine to generate charts from a CSV dataset.

Example:

    python scripts/visualize_csv.py examples/sample_data.csv

By default, charts are saved in:

    visualizations/

Specify another output directory:

    python scripts/visualize_csv.py examples/sample_data.csv --output-dir reports/charts

Limit the number of categories displayed in bar charts:

    python scripts/visualize_csv.py examples/sample_data.csv --max-categories 10

Supported visualizations include:

- Numerical histograms.
- Categorical bar charts.
- Numerical correlation heatmaps.

Identifier-like columns are excluded from relevant numerical visualizations.

## 8. Run the Complete DataLens AI Workflow

The orchestrator runs the analysis, report generation, and visualization stages.

Basic workflow:

    python run_datalens.py examples/sample_data.csv

The workflow produces:

- JSON analysis results.
- Markdown data-quality report.
- Dataset visualizations.
- A final execution summary.

### Include potential duplicate detection

    python run_datalens.py examples/sample_data.csv --match-columns Name City

### Clean before analysis

    python run_datalens.py examples/messy_data.csv --clean --drop-duplicates --trim-whitespace --standardize-missing

This requests the selected cleaning operations before analysis.

### Combine cleaning and potential duplicate detection

    python run_datalens.py examples/messy_data.csv --clean --drop-duplicates --trim-whitespace --match-columns Name City

Important:

Cleaning flags require the `--clean` option.

The original CSV is preserved.

## 9. Example Project Structure

    DataLens-AI/
    |
    |-- SKILL.md
    |-- README.md
    |-- requirements.txt
    |-- run_datalens.py
    |
    |-- scripts/
    |   |-- analyze_csv.py
    |   |-- clean_csv.py
    |   |-- generate_report.py
    |   |-- visualize_csv.py
    |
    |-- references/
    |   |-- scoring-methodology.md
    |   |-- usage-examples.md
    |
    |-- examples/
    |   |-- sample_data.csv
    |   |-- messy_data.csv
    |
    |-- reports/
    |
    |-- visualizations/

## 10. Understanding the Data Quality Score

DataLens AI uses the following custom formula:

    Quality Score =
    MAX(0, 100 - Missing Percentage - Duplicate Percentage)

The score is rounded to two decimal places.

It is an indicative DataLens metric, not an industry-standard measurement.

For the full calculation methodology and worked examples, consult:

    references/scoring-methodology.md

## 11. Troubleshooting

### Python is not recognised

Check whether Python is installed:

    python --version

If the command is unavailable, install Python and ensure it is added to the system PATH.

### A dependency is missing

Install the project dependencies:

    pip install -r requirements.txt

### CSV file not found

Check the filename and file location.

Use a relative or absolute path to the CSV file.

### Unsupported file type

DataLens AI accepts CSV input files for its analysis and cleaning workflows.

### Analysis fails

Check that:

- The input file exists.
- The file is accessible.
- The file contains valid CSV data.
- The selected matching columns exist.
- The output directory is writable.

### Potential duplicates are not detected

Check that:

- The selected matching columns exist.
- The records contain non-missing values in those columns.
- The selected values actually match.

## 12. Data Safety

DataLens AI is designed to process datasets locally.

Users should:

- Keep original datasets unchanged.
- Review cleaning operations before execution.
- Protect sensitive information.
- Review potential duplicates before making deletion decisions.
- Verify generated reports before relying on them.

## 13. Final Note

DataLens AI is intended to make CSV data inspection, cleaning, and reporting more transparent and reproducible.

Always review the analysis results and recommendations in the context of the dataset's intended use.
