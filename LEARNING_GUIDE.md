# Understand and reproduce the project

This guide assumes you know JavaScript and MERN, but are new to Python. Start by opening the saved notebook and reading one cell at a time. It contains the actual calculations; the report is a concise explanation of their results. Treat both as a study draft, verify the reasoning yourself and follow your university's rules on AI assistance.

## 1. Python concepts through JavaScript

| JavaScript | Python | Meaning here |
| --- | --- | --- |
| `const x = 42` | `x = 42` | Bind a name; Python does not use `const` |
| `const xs = [1, 2]` | `xs = [1, 2]` | Ordered list |
| `{name: 'TV'}` | `{'name': 'TV'}` | Dictionary of keys and values |
| `function square(x) { return x*x; }` | `def square(x): return x*x` | Define a function |
| `for (const x of xs)` | `for x in xs:` | Iterate; indentation defines the body |
| `import ... from ...` | `from sklearn... import ...` | Load a named library object |
| `array.map(...)` | `[f(x) for x in xs]` | List comprehension |
| Template string | `f'Degree {degree}'` | Put values inside text |
| `throw new Error(...)` | `raise ValueError(...)` | Stop with an error |
| Assertion | `assert condition` | Stop if a required invariant fails |

Python uses `True`, `False`, `None`, `and`, `or`, `not`. Use `**` for powers, not `^` (which means XOR). Use `==` to compare values. `=` assigns a value. A function or loop body starts after `:` and is indented. Lists start at index zero. `range(1, 6)` produces 1, 2, 3, 4, 5; the upper endpoint is excluded.

`Path` joins file paths without manually handling slashes. `ROOT / 'results'` is path construction, not division. The existing `.venv` is similar to a project-local dependency installation: it chooses a Python interpreter and its packages. Do not upload it to GitHub. `requirements.txt` lists the direct package versions used here.

## 2. The data objects

A pandas `DataFrame` is a table with named columns and row labels, similar to an array of objects viewed as a spreadsheet. A `Series` is one labeled column. NumPy arrays hold numeric data efficiently.

```python
data = pd.read_csv('data/Advertising.csv')
data.head(10)           # first ten rows
data['sales']          # Series: the target column
data[['TV', 'radio']]   # DataFrame: two predictor columns
```

Column names are case sensitive: the CSV uses `TV`, `radio`, `newspaper`, `sales`. The `Unnamed: 0` column is just source row numbers 1–200. Using it as an explanatory feature would make the model depend on row ordering, so it is removed after checking its sequence. It remains useful as an audit identifier in saved split and prediction files.

`X` means input features; `y` means target sales. `X_train` is a table with 160 rows and 3 columns, while `y_train` has 160 values. `.loc[...]` selects by row label, whereas `.iloc[...]` selects by row position. The CV splitter returns positions within the shuffled training table, so the explicit CV verification uses `.iloc`. Confusing these two can silently select the wrong observations.

## 3. Why split the observations?

Training is like practicing with examples whose answers you know. Testing checks examples that were not used to fit the model. `train_test_split(..., test_size=.20, random_state=42)` fixes one shuffled 80:20 split. The seed is a reproducibility setting, not a quality score. We never try several seeds to obtain a flattering result.

All models use the exact same 40 test rows. Otherwise, a model could look better because it was tested on easier observations. `results/split_membership.csv` records source IDs for both sets. The notebook asserts no overlap. It retains the 160-row fit for final evaluation rather than fitting on all 200 before computing test metrics.

## 4. Read the exploratory analysis

The mean is the average. Sample SD measures spread around that mean. Min and max show observed limits. For example, TV averages 147.0425 ($147,042.50), while mean sales is 14.0225 thousand units.

Pearson correlation measures straight-line association from −1 to +1. TV–sales is 0.7822, radio–sales is 0.5762 and newspaper–sales is 0.2283. TV has the strongest marginal linear relationship. The largest input–input correlation is 0.3541, so there is no strong pairwise input correlation here. This does not prove that all polynomial terms are well-conditioned.

The scatterplots show one channel at a time. They do not hold the other channels fixed and cannot establish causation. A curved pattern can suggest nonlinearity, but a visual impression is not enough: training-only CV checks whether nonlinear terms predict better. EDA uses all rows because the assignment requests descriptive analysis; no model choice is based on test patterns.

## 5. What a fitted regression does

The simple equation is:

```text
sales = 7.119638 + 0.046530 * TV
```

The intercept is the predicted sales at zero TV spending. The slope is the predicted change for another unit of TV spending, which here means another $1,000. A slope of 0.04653 means about 46.5 additional sales units in the fitted association. It is not a 4.653% increase.

The multiple equation is:

```text
sales = 2.979067 + 0.044730 * TV
                    + 0.189195 * radio
                    + 0.002761 * newspaper
```

Each multiple coefficient holds the other included channels fixed. Radio's 0.189195 means about 189.2 units per $1,000 conditional on TV and newspaper. The regression uses correlations in historical data, so it does not establish causal advertising returns. A small newspaper coefficient is not a significance test.

`model.fit(X_train, y_train)` estimates the coefficients by minimizing training squared residuals. `model.predict(X_test)` applies the fitted equation to new inputs. `fit` learns; `predict` calculates using what was learned. Do not call `fit` on the test data.

## 6. Understand the two metrics

A residual is `actual - prediction`. If actual sales is 10 and predicted sales is 12, the residual is −2 thousand units.

```text
RMSE = sqrt(sum(residual²) / n)
R²   = 1 - sum(residual²) / sum((actual - mean(actual))²)
```

RMSE uses the target's units and penalizes large mistakes strongly. Lower is better. Degree 2 test RMSE is 0.642581 thousand units, approximately 643 units. It is a summary of errors, not a guarantee that each future prediction is within 643 units.

R² is the fraction of evaluation-set variation explained relative to that set's mean. Higher is generally better; 1 is a perfect fit and 0 matches the mean reference. It is not classification accuracy or the percentage of predictions that are correct. Degree 5 test R² is −1.423718: its squared error exceeds that mean reference. A test mean baseline is retrospective, because the true mean of future outcomes is unavailable at prediction time.

## 7. Polynomial features and interactions

Degree 2 creates these nine inputs:

```text
TV, radio, newspaper,
TV², radio², newspaper²,
TV*radio, TV*newspaper, radio*newspaper
```

An interaction lets the effect of one channel depend on another. In an unscaled degree-2 equation, the slope with respect to TV would contain `b_TV + 2*b_TV²*TV + b_TV_radio*radio + b_TV_newspaper*newspaper`. The model is nonlinear in expenditure, but linear in its unknown coefficients. More terms do not mean more original data: there are still only 160 training examples.

With three inputs, degrees 1–5 have 3, 9, 19, 34 and 55 features excluding the intercept. The number is `comb(3 + degree, degree) - 1`. Degree 1 is the multiple linear model. `include_bias=False` leaves the intercept to `LinearRegression`, avoiding two constant columns.

The Pipeline first standardizes the three original inputs: subtract a training mean and divide by a training SD. It expands those standardized values, then standardizes the resulting terms. This controls numerical scale when computing powers. Because the transformations are invertible and all lower orders are included, it preserves the same polynomial function space. Expanded coefficients therefore refer to scaled terms, not raw dollars; the separately fitted simple/multiple coefficients are reported in original units.

## 8. Overfitting using the actual results

Training R² rises from 0.8957 at degree 1 to 0.9976 at degree 5. Each richer polynomial can reproduce a lower-degree fit, so its optimized training error cannot increase except for numerical roundoff. Unseen performance has no such guarantee.

Test RMSE falls from 1.7816 to 0.6426 to 0.5427 at degrees 1–3, then rises to 0.7861 at degree 4 and 8.7465 at degree 5. Overfitting becomes evident at degree 4 because training improves while testing deteriorates. Degree 5 fits training extremely closely yet predicts unseen cases poorly. The threshold can change with a different sample; it is not a universal rule that degree 4 always overfits.

More input terms can improve training fit while worsening generalization. This is why the company should not select the highest training R².

## 9. Training-only cross-validation and the Pipeline

Divide the 160 training rows into five groups of 32. Fit on four groups (128) and validate on the remaining group (32). Repeat so each group validates once. The test set remains outside this loop.

```text
raw training-fold inputs
  -> learn input means/SDs on the 128 fitting rows
  -> generate polynomial terms
  -> learn term means/SDs on those same fitting rows
  -> fit regression on those rows
  -> transform and predict the 32 validation rows with the learned steps
```

The Pipeline bundles these operations so Scikit-learn can clone and refit them separately inside every fold. Fitting scalers on all rows before CV would leak validation information into the fitting process. Although polynomial expansion itself does not learn data-dependent coefficients, it belongs inside the Pipeline along with both learned scalers.

Scikit-learn's `neg_root_mean_squared_error` returns negative RMSE because its scoring convention prefers larger values. The notebook negates those scores before averaging. It averages the **five RMSE values**, rather than taking a square root after averaging MSEs; those are different summaries.

| Degree | Mean CV RMSE | Fold SD |
| --- | ---: | ---: |
| 1 | 1.675810 | 0.266012 |
| 2 | 0.675898 | 0.278418 |
| 3 | 0.682031 | 0.289661 |
| 4 | 0.868078 | 0.377028 |
| 5 | 2.189645 | 3.084312 |

The assignment asks for the smallest mean CV RMSE, so choose degree 2. The SD uses `ddof=0` across five fold scores, describing their dispersion. It is not a confidence interval or proof that degree 2 statistically beats degree 3. Their mean difference is only 0.006132 thousand units. Degree 2 also uses fewer terms, which supports the simpler choice.

The test-only winner is degree 3. We acknowledge this without changing the CV decision. Repeatedly inspecting test scores and changing models would tune to test noise. In the notebook, section 5's selection computation precedes section 4's held-out diagnostic calculations for this reason. Numbered content follows the six requested topics, while execution order protects selection.

## 10. Reproduce and inspect the evidence

1. Open PowerShell in the project folder. Use the `.venv` interpreter commands in README; activation is optional.
2. Open `notebooks/sales_regression.ipynb` in Jupyter Lab or VS Code. Confirm the kernel is the existing `.venv`.
3. Read each Markdown explanation, then execute the next code cell. Inspect shapes and column names before moving on.
4. For a clean reproduction, restart the kernel, run all cells and save. Alternatively run `scripts/execute_notebook.py` using `.venv\Scripts\python.exe`.
5. Compare `results/model_comparison.csv` to the notebook. CSVs preserve full numerical precision; report tables round for readability.
6. Inspect `split_membership.csv`, `cv_fold_membership.csv`, `cross_validation_folds.csv`, `test_predictions.csv` and `selection.json` to trace every evaluation.
7. Read `verification_checks.csv`. The notebook recomputes metrics directly from residuals, predicts independently with `numpy.linalg.lstsq`, verifies identical test IDs, checks degree-1 equivalence and explicitly recomputes CV folds.
8. Run the report builder and Word export if you change the notebook's results. Read the updated report and recheck pagination before sharing.

`results/run_manifest.json` records the exact package versions, seed and SHA-256 of the CSV. The source is the supplied local copy; no replacement dataset or synthetic observations are used. The report and explanatory materials describe this particular run; if you alter the seed or modeling design, revise their numerical narrative and the checklist too.

Common issues: a `FileNotFoundError` usually means you launched from the wrong directory; run from the project root or its notebooks folder. A `ModuleNotFoundError` usually means the wrong kernel, so select the existing `.venv` first. If notebook outputs look out of order, restart and run all. A kernel-start permission failure may require allowing Jupyter to write its normal user runtime files. Word export requires installed Microsoft Word; the notebook and numerical analysis do not.

## 11. Questions to answer independently

Try explaining why degree 1 and multiple regression are equivalent; why a low training error can accompany disastrous predictions; why the selected degree differs from the best test degree; and why correlation cannot justify a causal budget recommendation. Find the actual rows supporting each answer.

Use a separate scratch copy for experiments. Do not change the official split to improve reported scores. If you explore regularization later, tune it inside training-only CV and obtain fresh evaluation evidence; it is outside this assignment's required candidate set.

Before submission, check every requirement in `ASSIGNMENT_CHECKLIST.md`, verify whether the university permits this assistance, disclose it where required and ensure you can explain every result. Private sharing is not a substitute for course permission to redistribute the dataset, assignment or completed work.
