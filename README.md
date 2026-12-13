# Advertising sales regression

A reproducible Python study of the supplied ISLR Advertising dataset. This is an AI-assisted study and technical-report draft for independent review under university academic integrity rules.

**Sharing with someone who has not used Python?** Follow [Run the project in VS Code](RUN_PROJECT_VSCODE.md). It covers first-time setup on another Windows computer, kernel selection, executing the notebook and opening every graph. The existing environment on this computer does not need to be recreated.

## Findings

Training-only five-fold CV selects **polynomial degree 2** (9 features plus intercept). Mean validation RMSE is **0.675898**, fold SD **0.278418**. Its held-out RMSE is **0.642581 thousand sales units** (about 643 units), and test R² is **0.986918**. Degree 3 has the lowest test RMSE on this particular split, but the CV selection is retained. Overfitting becomes evident at degree 4 and is severe at degree 5.

| Candidate | Train R² | Test R² | Train RMSE | Test RMSE | CV RMSE |
| --- | ---: | ---: | ---: | ---: | ---: |
| TV only | 0.591167 | 0.676695 | 3.256317 | 3.194472 | 3.304756 |
| Multiple / degree 1 | 0.895701 | 0.899438 | 1.644728 | 1.781600 | 1.675810 |
| Degree 2 | 0.986105 | 0.986918 | 0.600330 | 0.642581 | 0.675898 |
| Degree 3 | 0.991670 | 0.990667 | 0.464824 | 0.542742 | 0.682031 |
| Degree 4 | 0.994767 | 0.980422 | 0.368413 | 0.786099 | 0.868078 |
| Degree 5 | 0.997581 | -1.423718 | 0.250495 | 8.746499 | 2.189645 |

All RMSE values are in thousands of sales units. These are predictive associations, not causal effects of budget changes.

## Open and reproduce

Use the **existing** `.venv`; it is already configured. From PowerShell:

```powershell
Set-Location C:\advertising-sales-regression
.\.venv\Scripts\python.exe -m jupyter lab notebooks/sales_regression.ipynb
```

In Jupyter, confirm that the kernel uses the project `.venv`, then choose **Restart Kernel and Run All Cells** and save. Opening the delivered notebook already shows all saved outputs. In VS Code, select `.venv\Scripts\python.exe` as the notebook kernel.

For automatic execution with the existing interpreter:

```powershell
.\.venv\Scripts\python.exe scripts/execute_notebook.py
```

To regenerate the Word report and requirements from newly executed outputs:

```powershell
.\.venv\Scripts\python.exe scripts/build_report.py
```

To regenerate the matching native PDF, open the DOCX in Microsoft Word, use **File > Export > Create PDF/XPS**, and save as `report/technical_report.pdf`. Verify that the report remains 5–8 pages. The delivered DOCX and PDF have both been checked at eight pages. Automatic Word startup/export was unreliable on this computer, so no Word automation script is shipped.

`scripts/build_notebook.py` is the notebook source builder. Running it replaces the notebook with an unexecuted version; run `scripts/execute_notebook.py` afterward. It is unnecessary for ordinary notebook use. `scripts/render_pdf.ps1` creates ignored page images for layout review.

`scripts/build_pdf.py` is an optional ReportLab fallback when Word is unavailable. It reproduces the DOCX content and figures, but uses its own layout engine; recheck its pagination before sharing. The delivered PDF was exported natively from Word and matches the eight-page DOCX. `results/report_layout.json` records that verified native export; update its page count after any future manual export. After export and rendering, `scripts/audit_project.py` checks the deliverables and writes `results/final_audit.json`.

Only for a **new machine**, create an environment and install the pinned direct dependencies in `requirements.txt`. The reference interpreter is Python 3.14.5; other Python/package versions can produce slightly different floating-point results. The requirements file is not a full transitive lockfile. Do not reinstall the existing environment to review this project.

## Project map

- `Assignment Question.docx`: original brief, unchanged.
- `data/Advertising.csv`: official dataset supplied by the user, unchanged.
- `notebooks/sales_regression.ipynb`: self-contained executed analysis, explanations, assertions and figures.
- `report/technical_report.docx` and `.pdf`: matching eight-page technical-report draft.
- `results/`: CSV tables, PNG graphs, raw test predictions, split/fold membership, selection record, manifest and full assignment extraction.
- `LEARNING_GUIDE.md`: Python foundations, statistics, methodology and reproduction.
- `ASSIGNMENT_CHECKLIST.md`: detailed audit against the original assignment.
- `scripts/`: reproducible notebook/report creation, execution, export and audit utilities.

## Experimental controls and limitations

One shuffled 80:20 split, seed 42, provides 160 training and 40 identical test observations for every model. Five shuffled training folds are reused across candidates. The Pipeline standardizes original predictors, generates all polynomial powers and interactions, standardizes expanded features, and fits ordinary least squares. Every preprocessing step is refitted inside each CV fold. The minimum mean CV RMSE determines the degree before the first test predictions. SD uses `ddof=0` across five RMSE values; it is not a confidence interval.

The sequential row ID is excluded. Full-data EDA is descriptive as requested and does not guide tuning; this means the test data were visible during exploration. The required all-model test comparison is retrospective. One split and five folds cannot establish a universally best model. Avoid extrapolation or causal budget recommendations. The local dataset hash is recorded; the supplied copy was not independently matched against a fresh remote download.

## Private GitHub sharing and review

Repository: [sanjiths-github/sales_regression](https://github.com/sanjiths-github/sales_regression). Repository visibility is controlled by its GitHub settings; the destination was public when checked for the initial upload. Keep the notebook, reports, learning materials, scripts, results and supplied data together so another student can reproduce the work. `.gitignore` excludes the environment, caches, temporary renders, secrets and Office lock files. Check dataset redistribution and course sharing rules before sharing the dataset or original assignment. This project does not assert a redistribution license for those materials. A private repository is appropriate where course rules restrict access.

Understand and verify the analysis, write your own explanation where the course requires it, and disclose AI assistance in the university's required format. This draft does not establish that AI-generated work is permitted for submission. No frontend, backend or database is included.

References: the supplied assignment and CSV; [Scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html). The original CSV source specified in the assignment is `https://www.statlearning.com/s/Advertising.csv`.
