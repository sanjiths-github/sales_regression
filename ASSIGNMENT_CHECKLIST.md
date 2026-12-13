# Audit against the original assignment

The complete `Assignment Question.docx` was read, including all paragraphs and all four tables. A verbatim extraction in document order is saved as `results/assignment_requirements_extracted.md`. The original file and supplied CSV are unchanged. The numbering below follows the original assignment; the user's six analysis topics are all covered.

## Task 1: Exploratory data analysis

| Original requirement | Status and evidence |
| --- | --- |
| 1. Display first 10 observations | Complete: notebook section 1; `results/first_10_observations.csv`; report Table 2 |
| 2. Mean, standard deviation, minimum, maximum for each variable | Complete: notebook section 1; `descriptive_statistics.csv`; report Table 1. Sample SD uses ddof=1. The sequential identifier is excluded after verification. |
| 3. Correlation matrix | Complete: `correlation_matrix.csv`, `correlation_heatmap.png`; report Figure 1 and matrix |
| 4. Scatterplots for each channel against sales | Complete: `channel_scatterplots.png`; report Figure 2 |
| 5. Strongest linear relationship | Complete: TV, Pearson r=0.782224; notebook and report |
| Which channel has strongest relationship? | Answered: TV has the strongest marginal linear association, versus radio r=0.576223 and newspaper r=0.228299. |
| Any indication of nonlinear relationships? | Answered with qualifications: marginal plots suggest an incomplete additive linear description; training CV improves markedly from degree 1 to 2 (1.675810 to 0.675898 RMSE), supporting joint nonlinear prediction without proving a causal mechanism. |
| Are input features strongly correlated? | Answered: largest pairwise input r is radio–newspaper 0.354104, so none is strongly pairwise correlated. Expanded polynomial terms can still be correlated. |

## Task 2: Simple and multiple linear regression

| Original requirement | Status and evidence |
| --- | --- |
| Model 1: TV-only linear equation | Complete: notebook section 2; `linear_coefficients.csv`; report Table 4 and equation |
| Model 2: TV, radio and newspaper equation | Complete: same evidence, with all three predictors |
| 6. 80% training, 20% testing | Complete: 160/40, fixed seed 42; `split_membership.csv`; notebook assertions |
| 7. Train/test R² and train/test RMSE | Complete: `linear_metrics.csv`, `model_comparison.csv`; report Table 3 |
| 8. Interpret coefficients | Complete: original-unit marginal TV interpretation, conditional multiple slopes, intercept caveat and association/causation distinction in notebook, report and learning guide |
| Does adding features necessarily improve testing? | Answered: no. Multiple improves here (test RMSE 3.194472 to 1.781600), but extra terms at degrees 4–5 worsen held-out performance. |

## Task 3: Polynomial regression and model complexity

| Original requirement | Status and evidence |
| --- | --- |
| All three inputs; include powers and interactions | Complete: full `PolynomialFeatures(..., include_bias=False)` inside the Pipeline |
| 9. Use sklearn PolynomialFeatures | Complete: notebook polynomial builder |
| 10. Train degrees 1 through 5 | Complete: all fitted on the same 160 rows |
| Supplied feature-count table: 3, 9, 19, 34, 55 | Complete: assertions and `polynomial_feature_counts.csv`; report feature-count table. Intercept excluded. |
| 11. Train/test R² | Complete: `polynomial_metrics.csv`; report Table 5 |
| 12. Train/test RMSE | Complete: same evidence |
| 13. Plot training and test errors by order | Complete: `model_complexity.png` includes RMSE and R² curves; report Figure 3 |
| Does training R² increase? | Answered: yes, 0.895701 → 0.997581; nested least-squares spaces explain why. |
| Does testing R² increase too? | Answered: rises through degree 3, then falls at 4 and becomes negative at 5. |
| When is overfitting evident? | Answered: at degree 4 relative to degree 3; severe at degree 5. This is a sample-specific diagnostic. |
| Which order and why? | Answered: test-only retrospective choice is degree 3; final choice is degree 2 by the required CV rule, with fewer terms. |

## Task 4: Five-fold CV using a Pipeline

| Original requirement | Status and evidence |
| --- | --- |
| 14. Polynomial features for orders 1–5 | Complete: whole Pipeline supplied to `cross_validate` |
| 15. Five-fold cross-validation | Complete: shuffled KFold(n_splits=5, random_state=42), training only; same folds for every model |
| 16. Mean validation RMSE | Complete: `cross_validation_summary.csv` and raw `cross_validation_folds.csv`; report Table 6 |
| 17. Standard deviation of validation RMSE | Complete: SD of five positive fold RMSEs using ddof=0; report Table 6; SD is not a confidence interval |
| Minimize mean CV RMSE over degrees 1–5 | Complete: degree 2 selected before computing test predictions; `selection.json` |
| Which degree has lowest CV error? | Answered: degree 2, mean 0.675898, SD 0.278418 |
| Same as test-based selection? | Answered: no; test-only minimum is degree 3, RMSE 0.542742. Final recommendation retains degree 2. |
| Why avoid repeated test-based selection? | Answered: tuning to test noise biases final evaluation optimistically; notebook, report and learning guide |
| Pipeline; fold-independent preprocessing | Complete: both StandardScalers, PolynomialFeatures and LinearRegression are refitted in each training fold; explicit fold replay confirms scores. |
| User requirement: CV only on training set | Complete: source IDs in `cv_fold_membership.csv` are disjoint from test IDs; no cross-validation on all 200 rows |

## Original sections 5–6: Comparison and submission

| Original requirement | Status and evidence |
| --- | --- |
| Final table on the same held-out test set | Complete: `model_comparison.csv`; report Table 7; six distinct models. Multiple regression is polynomial degree 1 and appears once. |
| Required columns: model, train R², test R², test RMSE, CV RMSE | Complete, including CV for the TV-only baseline; CSV also adds train RMSE, SD, degree and feature count |
| Recommendation based on generalization, complexity, interpretability | Complete: degree 2; lowest mean CV error, nine terms rather than nineteen for degree 3, explanation of interaction interpretability cost |
| Python Jupyter Notebook | Complete: `notebooks/sales_regression.ipynb`, executed and saved with all outputs |
| 5–8 page report with required plots and comparison tables | Report built in `report/technical_report.docx`, exported to matching PDF; actual page count and layout verification recorded in `results/final_audit.json` |
| Explain model-selection decisions, not just numbers | Complete: CV/test disagreement, small degree-2 versus degree-3 CV difference, degree-4/5 overfitting and interpretation tradeoffs explained |

## Additional user deliverables and verification

- `README.md`, `LEARNING_GUIDE.md`, `ASSIGNMENT_CHECKLIST.md`, `requirements.txt` and `.gitignore` are included.
- `RUN_PROJECT_VSCODE.md` provides Windows setup commands for a new computer, VS Code kernel selection, complete notebook execution, graph locations and troubleshooting. The report uses an academic title, numbered references with links and a factual AI assistance statement. No university-specific policy or citation style was supplied.
- The existing environment is reused; no packages were installed and no environment was recreated.
- All graphs and comparison tables are saved inside `results/` and displayed in the notebook.
- The original-unit linear coefficients, polynomial feature names, raw test predictions and CV fold scores are saved for independent inspection.
- Test metrics were independently recomputed from residual sums; all model predictions were checked against NumPy least squares. Degree-1 predictions match multiple regression; training R² is monotone; all candidate test IDs match; explicit CV replay agrees with Scikit-learn scoring.
- The source hash and direct package versions are saved in `run_manifest.json`. Requirements pin those actual installed versions.
- No frontend, backend or database is included. The GitHub destination is `https://github.com/sanjiths-github/sales_regression`; it was public when checked for the initial upload.
- The environment, caches, temporary render images, secrets and lock files are ignored for private GitHub sharing.

## Outstanding matters and limits

No assignment implementation item is outstanding. Both native Word and PDF versions are eight pages, and all eight rendered pages have been inspected. The machine-readable final audit records deliverable existence, execution status and page counts after export and rendering.

Student review remains necessary: verify institutional rules, disclose AI assistance where required, understand and reproduce the calculations, and check sharing/redistribution rights for the supplied assignment and dataset. Those decisions cannot be certified from the assignment document. Repository visibility must be managed in accordance with those rules.

The supplied local CSV is used as directed. It has the expected 200 observations and schema, and its SHA-256 is recorded. A fresh remote copy could not be retrieved through the web tool, so byte-for-byte identity with the current remote URL is not independently verified. This does not block analysis of the user's official supplied file.

One split and five folds give sample-dependent results, and full-data EDA makes the held-out set visible descriptively. No feature or degree choice was adapted to its observed test performance. No causal inference, statistical significance claim or deployment validation is implied.
