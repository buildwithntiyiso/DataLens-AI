
# DataLens AI — Data Quality Scoring Methodology

Version: 1.0

## 1. Overview

DataLens AI calculates a custom indicative data-quality score using two measurable characteristics:

1. Missing-value percentage.
2. Exact duplicate-row percentage.

The score provides a simple indication of these two data-quality issues in a dataset.

It does not measure every possible dimension of data quality.

## 2. Scoring Formula

The DataLens AI scoring formula is:

    Quality Score =
    MAX(0, 100 - Missing Percentage - Duplicate Percentage)

The final score is rounded to two decimal places.

The minimum score is 0.

The maximum score is 100.

## 3. Missing-Value Percentage

Missing-value percentage measures the proportion of dataset cells that contain missing values.

Formula:

    Missing Percentage =
    (Total Missing Cells / Total Dataset Cells) * 100

Where:

- Total Missing Cells is the sum of missing values across all columns.
- Total Dataset Cells is the number of rows multiplied by the number of columns.

Example:

A dataset contains:

- 10 rows.
- 6 columns.
- 60 total cells.
- 3 missing cells.

Calculation:

    (3 / 60) * 100 = 5%

The missing-value percentage is 5%.

### Column-Level Missing Values

DataLens AI also calculates missing values for individual columns.

Formula:

    Column Missing Percentage =
    (Missing Values in Column / Total Dataset Rows) * 100

This helps identify which columns require attention.

## 4. Exact Duplicate Percentage

Exact duplicate percentage measures the proportion of rows identified as exact duplicates.

Formula:

    Duplicate Percentage =
    (Exact Duplicate Rows / Total Dataset Rows) * 100

Example:

A dataset contains:

- 10 rows.
- 0 exact duplicate rows.

Calculation:

    (0 / 10) * 100 = 0%

The duplicate percentage is 0%.

Important:

DataLens AI uses Pandas duplicated-row detection.

The first occurrence of a record is retained when counting duplicate rows. Subsequent identical rows are counted as duplicates.

## 5. Worked Quality Score Example

Consider a dataset with:

- 10 rows.
- 6 columns.
- 60 total cells.
- 3 missing cells.
- 0 exact duplicate rows.

Step 1: Calculate missing percentage.

    (3 / 60) * 100 = 5%

Step 2: Calculate duplicate percentage.

    (0 / 10) * 100 = 0%

Step 3: Apply the DataLens AI formula.

    MAX(0, 100 - 5 - 0)

    Quality Score = 95%

The resulting DataLens AI quality score is 95.00%.

## 6. Another Worked Example

Consider a dataset with:

- 100 rows.
- 5 columns.
- 500 total cells.
- 25 missing cells.
- 5 exact duplicate rows.

Step 1: Missing percentage.

    (25 / 500) * 100 = 5%

Step 2: Duplicate percentage.

    (5 / 100) * 100 = 5%

Step 3: Quality score.

    MAX(0, 100 - 5 - 5)

    Quality Score = 90%

The resulting score is 90.00%.

## 7. Score Interpretation

The following ranges are descriptive guidance used by DataLens AI. They are not externally validated industry benchmarks.

| Score | Interpretation |
|---|---|
| 90–100 | High score |
| 75–89.99 | Moderate score |
| 50–74.99 | Low score |
| 0–49.99 | Very low score |

A high score does not guarantee that a dataset is accurate, complete, consistent, valid, or suitable for its intended purpose.

Always examine the underlying findings.

## 8. Important Limitations

The DataLens AI score is a custom indicative metric.

It is not an industry-standard data-quality score.

The formula only considers:

- Missing values.
- Exact duplicate rows.

It does not directly measure:

- Accuracy.
- Validity.
- Consistency.
- Timeliness.
- Referential integrity.
- Format compliance.
- Business-rule compliance.
- Statistical anomalies.
- Potential duplicates.

Potential duplicates detected using selected matching columns are reported separately and are not included in the score.

## 9. Empty and Invalid Datasets

A dataset must contain usable records and columns for meaningful analysis.

If the dataset contains zero rows or zero columns, percentages and scores may not provide meaningful information.

DataLens AI should report loading or analysis errors rather than fabricate a score.

## 10. Rounding

DataLens AI rounds the final quality score to two decimal places.

Missing-value and duplicate percentages are also rounded to two decimal places in the output.

Calculations should use the underlying numerical values before presentation rounding.

## 11. Reproducibility

For reproducible results:

1. Use the same source CSV file.
2. Use the same dataset contents.
3. Use the same analysis version.
4. Apply the same matching-column selections.
5. Apply the same cleaning operations, if any.

Cleaning a dataset can change the missing-value and duplicate percentages. Therefore, analyze the cleaned output separately rather than assuming its quality score.
s
## 12. Final Principle

The DataLens AI quality score is intended to support data inspection and decision-making.

It should always be accompanied by the underlying missing-value and duplicate findings.

Users should investigate the dataset's actual requirements before deciding whether it is suitable for use.
