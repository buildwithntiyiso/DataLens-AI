# DataLens AI

**A Python-powered CSV analysis and data-quality reporting tool.**

DataLens AI is a command-line data analysis project that helps users inspect CSV datasets, identify data-quality issues, detect duplicate records, profile columns, generate statistical summaries, clean selected data issues, and produce visual reports.

The project combines individual Python scripts into one integrated workflow, making CSV analysis easier to run and reproduce.

## Features

### 1. CSV Data Analysis
- Load and inspect CSV datasets.
- Calculate dataset dimensions and total cell counts.
- Identify missing values and calculate missing-value percentages.
- Detect exact duplicate records.
- Identify potential duplicate records using user-selected matching columns.
- Report the CSV row numbers associated with potential duplicate groups.
- Generate numerical statistics for numeric columns.
- Profile columns using data types, unique values, missing values, and other characteristics.

### 2. Data Quality Scoring
DataLens AI calculates a data-quality score using missing-value and exact-duplicate percentages.

**Scoring formula:**

`Quality Score = max(0, 100 - Missing Percentage - Duplicate Percentage)`

The score is a project-defined indicator. It is not an externally validated industry-standard data-quality rating.

Potential duplicates are reported separately and are not automatically included in the score.

See [`references/scoring-methodology.md`](references/scoring-methodology.md) for the full methodology and worked examples.

### 3. CSV Cleaning
The cleaning script supports:
- Removing exact duplicate records when requested.
- Trimming leading and trailing whitespace.
- Standardising recognised missing-value representations.
- Saving cleaned data to a separate CSV file.

The original input file is not overwritten by the cleaning workflow.

### 4. Markdown Reports
Generate structured Markdown reports containing data-quality findings, dataset information, column profiles, duplicate details, statistical summaries, and recommendations.

### 5. Data Visualisation
Generate charts to help explore datasets, including:
- Histograms for eligible numeric columns.
- Bar charts for categorical columns.
- Correlation heatmaps for eligible numeric columns.

Identifier-like columns are excluded from selected statistical visualisations to avoid misleading charts.

### 6. Integrated Workflow
Run the complete analysis process through one command. The orchestrator coordinates cleaning when requested, CSV analysis, report generation, and visualisation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | CSV processing and data analysis |
| NumPy | Numerical operations |
| Matplotlib | Data visualisation |

## Requirements

- Python 3.14.6 (tested).
- Other Python versions have not yet been independently verified.
- `pip` package installer.
- A CSV dataset to analyse.

## Installation

Clone or download the project, then open a terminal in the project directory.

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

Run the complete workflow using the included sample dataset:

```bash
python run_datalens.py examples/sample_data.csv
```

To identify potential duplicate records using selected columns:

```bash
python run_datalens.py examples/sample_data.csv --match-columns Name City
```

The workflow generates analysis results, a Markdown report, and visualisation files.

## Usage

### Run CSV Analysis

```bash
python scripts/analyze_csv.py examples/sample_data.csv
```

Save the analysis results to a specified JSON file:

```bash
python scripts/analyze_csv.py examples/sample_data.csv --output reports/analysis_results.json
```

Check for potential duplicates using selected columns:

```bash
python scripts/analyze_csv.py examples/sample_data.csv --match-columns Name City --output reports/analysis_results.json
```

### Clean a CSV Dataset

```bash
python scripts/clean_csv.py examples/messy_data.csv --output reports/cleaned_data.csv --drop-duplicates --trim-whitespace --standardize-missing
```

Cleaning options can be selected independently. The output is saved separately from the original dataset.

### Generate a Markdown Report

```bash
python scripts/generate_report.py reports/analysis_results.json
```

Specify a custom report destination:

```bash
python scripts/generate_report.py reports/analysis_results.json --output reports/custom_report.md
```

### Generate Visualisations

```bash
python scripts/visualize_csv.py examples/sample_data.csv
```

Specify an output directory:

```bash
python scripts/visualize_csv.py examples/sample_data.csv --output-dir reports/charts
```

Set the maximum number of categories displayed in categorical charts:

```bash
python scripts/visualize_csv.py examples/sample_data.csv --max-categories 10
```

### Run the Complete Workflow

Basic workflow:

```bash
python run_datalens.py examples/sample_data.csv
```

Analysis with potential duplicate detection:

```bash
python run_datalens.py examples/sample_data.csv --match-columns Name City
```

Clean a dataset before analysis:

```bash
python run_datalens.py examples/messy_data.csv --clean --drop-duplicates --trim-whitespace --standardize-missing
```

Clean and analyse using selected matching columns:

```bash
python run_datalens.py examples/messy_data.csv --clean --drop-duplicates --trim-whitespace --match-columns Name City
```

**Important:** Cleaning options such as `--drop-duplicates` and `--trim-whitespace` require the `--clean` option when using the integrated workflow.

## Project Structure

The `reports/` and `visualizations/` directories are generated at runtime and are not included in the release archive.

```text
DataLens-AI/
│
├── SKILL.md
├── README.md
├── requirements.txt
├── run_datalens.py
│
├── scripts/
│   ├── analyze_csv.py
│   ├── clean_csv.py
│   ├── generate_report.py
│   └── visualize_csv.py
│
├── references/
│   ├── scoring-methodology.md
│   └── usage-examples.md
│
├── examples/
│   ├── sample_data.csv
│   ├── messy_data.csv
│   └── ...
│
├── reports/
│
└── visualizations/
```

Generated files and additional example files may vary depending on the workflow executed.

## Generated Outputs

Depending on the selected commands, DataLens AI can generate:

| Output | Description |
|---|---|
| Analysis JSON | Structured dataset analysis and data-quality results |
| Markdown report | Human-readable analysis report |
| Cleaned CSV | A separate cleaned dataset |
| PNG charts | Histograms, categorical bar charts, and correlation heatmaps |

The integrated workflow uses the `reports/` and `visualizations/` directories by default.

## Component Versions

The current project component versions are:

| Component | Version |
|---|---:|
| CSV Analyzer | 1.2.0 |
| Report Generator | 2.1.0 |
| Visualisation Generator | 1.1.0 |
| Workflow Orchestrator | 1.1.0 |

## Data Safety and Limitations

- DataLens AI is designed to process CSV files locally using Python.
- The cleaning workflow saves results separately instead of overwriting the original input.
- Potential duplicate detection identifies records for review; it does not automatically remove them.
- Exact duplicate detection and potential duplicate detection are separate operations.
- A high data-quality score does not guarantee that a dataset is accurate, complete, valid, or suitable for a particular business purpose.
- Users should review cleaning decisions and generated findings before using the results in production or business decisions.

## Documentation

Additional project documentation:

- [`SKILL.md`](SKILL.md) — Instructions for using DataLens AI as an agent skill.
- [`references/scoring-methodology.md`](references/scoring-methodology.md) — Data-quality scoring formula, assumptions, and examples.
- [`references/usage-examples.md`](references/usage-examples.md) — Installation instructions, command examples, workflows, and troubleshooting.

## Project Purpose

DataLens AI was developed as a practical Python project to demonstrate skills in:

- Data analysis and data manipulation.
- Python scripting and modular programming.
- Data-quality assessment.
- CSV processing and validation.
- Statistical analysis.
- Data visualisation.
- Command-line application development.
- Technical documentation and workflow automation.

The project is also structured to support use as an agent skill in compatible AI development environments.

---

**DataLens AI — Making CSV data easier to inspect, understand, and analyse.**