"""Create a self-contained teaching notebook; run with the existing .venv."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
for folder in ['notebooks', 'results', 'report']:
    (ROOT / folder).mkdir(exist_ok=True)
cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip()))

md('''# Advertising sales regression
Executed study draft for independent student review. Read the university's academic integrity rules, understand the analysis, and disclose AI assistance where required. No authorship declaration is implied.

Six sections follow the assignment. Dollar expenditures and sales are both measured in thousands. The supplied CSV is the source of all numerical results. Model selection uses only the training data; the held-out set is opened after the choice is recorded.''')
code('''from pathlib import Path
import sys, json, hashlib, platform
import importlib.metadata as metadata
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, Markdown
from sklearn.model_selection import train_test_split, KFold, cross_validate
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.base import clone

ROOT = Path.cwd() if (Path.cwd() / 'data/Advertising.csv').exists() else Path.cwd().parent
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)
SEED = 42
FEATURES = ['TV', 'radio', 'newspaper']
sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 180, 'axes.titleweight': 'bold'})
def savefig(name):
    plt.savefig(OUT / (name + '.png'), bbox_inches='tight')
    plt.show()
    plt.close()
def table(df, name, index=False):
    df.to_csv(OUT / (name + '.csv'), index=index)
    display(df.round(6))
def rmse(a, b): return float(np.sqrt(mean_squared_error(a, b)))
print('Python:', platform.python_version(), '| Seed:', SEED)''')
md('''## 1. Exploratory data analysis
The original row number is an identifier, not advertising expenditure. Inspect all observations for quality issues; do not remove unusual values simply because they are extreme. Full-data EDA is descriptive as requested; no transformation or degree is learned from its target relationships.''')
code('''raw = pd.read_csv(ROOT / 'data/Advertising.csv')
assert list(raw.columns) == ['Unnamed: 0', 'TV', 'radio', 'newspaper', 'sales']
assert np.array_equal(raw['Unnamed: 0'], np.arange(1, len(raw) + 1))
data = raw.drop(columns='Unnamed: 0')
assert data.shape == (200, 4)
assert data.notna().all().all() and np.isfinite(data.to_numpy()).all()
assert (data >= 0).all().all()
quality = pd.DataFrame({'check': ['Rows', 'Missing cells', 'Duplicate measurement rows', 'Excluded ID columns'],
                        'value': [len(data), int(data.isna().sum().sum()), int(data.duplicated().sum()), 1]})
table(quality, 'data_quality')
table(data.head(10), 'first_10_observations')
summary = data.agg(['mean', 'std', 'min', 'max']).T
table(summary, 'descriptive_statistics', index=True)
corr = data.corr()
table(corr, 'correlation_matrix', index=True)
fig, ax = plt.subplots(figsize=(6, 4))
sns.heatmap(corr, annot=True, fmt='.3f', vmin=-1, vmax=1, cmap='vlag', ax=ax)
ax.set_title('Pearson correlations, all 200 observations')
savefig('correlation_heatmap')
fig, axes = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
for ax, feature in zip(axes, FEATURES):
    sns.regplot(data=data, x=feature, y='sales', ci=None, scatter_kws={'alpha': .65, 's': 22}, line_kws={'color': '#b34329'}, ax=ax)
    ax.set(xlabel=f'{feature} expenditure ($1,000)', ylabel='Sales (1,000 units)', title=f"r = {corr.loc[feature, 'sales']:.3f}")
fig.suptitle('Advertising and sales: straight lines are descriptive fits')
fig.tight_layout()
savefig('channel_scatterplots')
display(Markdown(f"TV has the strongest marginal linear association with sales (r={corr.loc['TV','sales']:.3f}); radio is {corr.loc['radio','sales']:.3f} and newspaper {corr.loc['newspaper','sales']:.3f}. The largest absolute input correlation is {corr.loc[FEATURES,FEATURES].where(~np.eye(3,dtype=bool)).abs().max().max():.3f}, so none is strongly pairwise correlated. Scatterplots suggest that a single straight-line effect may be incomplete, but marginal plots alone do not establish nonlinearity. Training CV below tests whether joint nonlinear terms help. Association does not establish causation."))''')
md('''## 2. Simple and multiple linear regression
Make the split once and preserve the exact row membership. R² = 1 - SSE/SST; it can be negative on unseen data. RMSE = sqrt(mean squared residual), in thousands of sales units. Training scores describe fit, not generalization.''')
code('''train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=.20, random_state=SEED)
X_train, X_test = data.loc[train_idx, FEATURES], data.loc[test_idx, FEATURES]
y_train, y_test = data.loc[train_idx, 'sales'], data.loc[test_idx, 'sales']
assert len(train_idx) == 160 and len(test_idx) == 40 and not set(train_idx) & set(test_idx)
split = pd.DataFrame({'source_row_id': raw['Unnamed: 0'], 'split': ['train' if i in set(train_idx) else 'test' for i in range(len(data))]})
table(split.groupby('split').size().rename('n').reset_index(), 'split_counts')
split.to_csv(OUT / 'split_membership.csv', index=False)
simple = LinearRegression().fit(X_train[['TV']], y_train)
multiple = LinearRegression().fit(X_train, y_train)
coefficients = pd.DataFrame([
    {'model': name, 'term': term, 'coefficient': value}
    for name, model, names in [('Simple', simple, ['TV']), ('Multiple', multiple, FEATURES)]
    for term, value in zip(['Intercept'] + names, [model.intercept_] + list(model.coef_))])
table(coefficients, 'linear_coefficients')
for name, model, names in [('Simple', simple, ['TV']), ('Multiple', multiple, FEATURES)]:
    equation = f"sales = {model.intercept_:.6f}" + ''.join(f" {v:+.6f}*{n}" for n,v in zip(names,model.coef_))
    display(Markdown(f'**{name}:** `{equation}`.'))
display(Markdown(f"In the simple model, another $1,000 of TV expenditure is associated with {simple.coef_[0]:.4f} thousand units of predicted sales. In the multiple model, the corresponding conditional changes are TV {multiple.coef_[0]:.4f}, radio {multiple.coef_[1]:.4f}, and newspaper {multiple.coef_[2]:.4f} thousand units, holding other channels fixed. The intercept predicts sales with all included spending at zero; this boundary prediction should be treated cautiously. Newspaper's conditional coefficient can differ from its marginal correlation because other channels are controlled. These coefficients are associations, not causal returns."))''')
md('''## 3. Polynomial regression, degrees 1–5
Each model contains all powers and interactions through its degree. It remains linear in its fitted coefficients. We scale inputs before expansion and scale expanded columns for numerical stability. Scaling is invertible and changes the basis, not the available polynomial functions. `include_bias=False` avoids duplicating the regression intercept.

For methodological clarity, degree selection is completed using training-only CV in section 5 before any test predictions. Section 4 then uses the required test curves as retrospective diagnostics.''')
code('''def polynomial_pipeline(degree):
    return Pipeline([('input_scale', StandardScaler()),
                     ('poly', PolynomialFeatures(degree=degree, include_bias=False)),
                     ('term_scale', StandardScaler()),
                     ('regression', LinearRegression())])
polynomials = {degree: polynomial_pipeline(degree) for degree in range(1, 6)}
feature_counts = pd.DataFrame({'degree': range(1,6), 'features_excluding_bias': [3,9,19,34,55]})
table(feature_counts, 'polynomial_feature_counts')
for degree, model in polynomials.items():
    model.fit(X_train, y_train)
    names = model.named_steps['poly'].get_feature_names_out(FEATURES)
    assert len(names) == feature_counts.loc[degree-1, 'features_excluding_bias']
    pd.DataFrame({'term_in_standardized_inputs': names}).to_csv(OUT / f'polynomial_terms_degree_{degree}.csv', index=False)
print('Degree 2 terms:', polynomials[2].named_steps['poly'].get_feature_names_out(FEATURES))''')
md('''## 5. Training-only 5-fold cross-validation (performed before test evaluation)
Every fold fits a new clone of the complete Pipeline on 128 training rows, then validates on 32 other training rows. The held-out 40 test rows never enter CV. The chosen degree minimizes the arithmetic mean of the five fold RMSEs. The reported SD is the population standard deviation across those five values (`ddof=0`), not a confidence interval.''')
code('''folds = list(KFold(n_splits=5, shuffle=True, random_state=SEED).split(X_train))
fold_membership = []
for fold, (fit_pos, val_pos) in enumerate(folds, 1):
    assert not set(fit_pos) & set(val_pos)
    assert not set(train_idx[val_pos]) & set(test_idx)
    fold_membership.extend({'source_row_id': int(raw.loc[train_idx[p], 'Unnamed: 0']), 'validation_fold': fold} for p in val_pos)
pd.DataFrame(fold_membership).sort_values('source_row_id').to_csv(OUT / 'cv_fold_membership.csv', index=False)
cv_rows, fold_rows = [], []
for name, degree, model, X in [('Simple', 0, LinearRegression(), X_train[['TV']])] + [
        ('Multiple' if d == 1 else f'Polynomial {d}', d, m, X_train) for d,m in polynomials.items()]:
    scores = cross_validate(model, X, y_train, cv=folds, scoring='neg_root_mean_squared_error', error_score='raise')
    values = -scores['test_score']
    cv_rows.append({'model': name, 'degree': degree, 'cv_rmse_mean': values.mean(), 'cv_rmse_std': values.std(ddof=0)})
    fold_rows.extend({'model': name, 'degree': degree, 'fold': i+1, 'validation_rmse': v} for i,v in enumerate(values))
cv_results = pd.DataFrame(cv_rows)
fold_results = pd.DataFrame(fold_rows)
table(cv_results, 'cross_validation_summary')
table(fold_results, 'cross_validation_folds')
best_degree = int(cv_results.loc[cv_results.degree > 0].sort_values('cv_rmse_mean').iloc[0].degree)
selection = {'criterion': 'minimum mean training-only 5-fold validation RMSE', 'selected_degree': best_degree, 'seed': SEED, 'test_used_for_selection': False}
(OUT / 'selection.json').write_text(json.dumps(selection, indent=2))
print('Locked choice before test predictions:', selection)
fig, ax = plt.subplots(figsize=(7,3.7))
c = cv_results[cv_results.degree > 0]
ax.errorbar(c.degree, c.cv_rmse_mean, yerr=c.cv_rmse_std, marker='o', capsize=5)
ax.set(xlabel='Polynomial degree', ylabel='Validation RMSE (1,000 units)', xticks=range(1,6), title='Training-only 5-fold CV: mean +/- fold SD')
savefig('cross_validation_error')''')
md('''## 4. Model complexity and overfitting diagnostics
The CV choice is now frozen. Evaluate all required models on the identical held-out observations. Multiple regression and polynomial degree 1 span the same model, so they appear once in the overall table and are checked for identical predictions.''')
code('''models = {'Simple': (simple, ['TV'], 0, 1), 'Multiple': (multiple, FEATURES, 1, 3)}
models.update({f'Polynomial {d}': (m, FEATURES, d, int(feature_counts.loc[d-1,'features_excluding_bias'])) for d,m in polynomials.items() if d > 1})
rows, predictions = [], []
for name, (model, features, degree, count) in models.items():
    train_pred, test_pred = model.predict(X_train[features]), model.predict(X_test[features])
    rows.append({'model': name, 'degree': degree, 'features': count,
                 'train_r2': r2_score(y_train,train_pred), 'test_r2': r2_score(y_test,test_pred),
                 'train_rmse': rmse(y_train,train_pred), 'test_rmse': rmse(y_test,test_pred)})
    predictions.extend({'model': name, 'source_row_id': int(raw.loc[i,'Unnamed: 0']), 'actual': float(y), 'prediction': float(p), 'residual': float(y-p)} for i,y,p in zip(test_idx,y_test,test_pred))
comparison = pd.DataFrame(rows).merge(cv_results.drop(columns='degree'), on='model')
table(comparison, 'model_comparison')
table(comparison[comparison.degree > 0], 'polynomial_metrics')
table(comparison[comparison.degree <= 1], 'linear_metrics')
predictions = pd.DataFrame(predictions)
predictions.to_csv(OUT / 'test_predictions.csv', index=False)
poly_metrics = comparison[comparison.degree > 0]
fig, axes = plt.subplots(1,2, figsize=(10,3.5))
for ax, metric, label in zip(axes, ['rmse','r2'], ['RMSE (1,000 units)', 'R²']):
    for subset in ['train','test']:
        ax.plot(poly_metrics.degree, poly_metrics[f'{subset}_{metric}'], 'o-', label=subset)
    ax.set(xlabel='Polynomial degree', ylabel=label, xticks=range(1,6), title=f'{label}: fit versus held-out performance')
    ax.legend()
fig.tight_layout()
savefig('model_complexity')
best_test_degree = int(poly_metrics.loc[poly_metrics.test_rmse.idxmin(), 'degree'])
changes = poly_metrics.set_index('degree')[['train_rmse','test_rmse']].diff()
overfit_degrees = changes.index[(changes.train_rmse < 0) & (changes.test_rmse > 0)].tolist()
display(Markdown(f"Training R² rises across degrees: {', '.join(f'{v:.6f}' for v in poly_metrics.train_r2)}. Test R² is {', '.join(f'{v:.6f}' for v in poly_metrics.test_r2)}, so it need not rise. Relative to the preceding degree, lower training RMSE accompanied by higher test RMSE occurs at degrees {overfit_degrees}; these are empirical signs of overfitting on this split, not a universal threshold. The test-only minimum is degree {best_test_degree}, while CV selects degree {best_degree}. {'They agree.' if best_test_degree == best_degree else 'They differ; retain the CV choice because the test set is for final assessment.'} Repeated test-based choices adapt the analysis to test noise, making the reported performance optimistic. More features do not guarantee better test performance: compare the actual rows above."))''')
md('''## 6. Overall comparison, recommendation and verification
The final candidate is selected by the assignment's CV rule, with complexity and interpretability discussed as tradeoffs. No further refit on the combined data is used in the reported test evaluation.''')
code('''chosen_name = 'Multiple' if best_degree == 1 else f'Polynomial {best_degree}'
chosen = comparison.set_index('model').loc[chosen_name]
selected_model = polynomials[best_degree]
selected_test = selected_model.predict(X_test)
fig, axes = plt.subplots(1,2,figsize=(10,3.5))
axes[0].scatter(y_test, selected_test, alpha=.8)
limits = [min(y_test.min(),selected_test.min()), max(y_test.max(),selected_test.max())]
axes[0].plot(limits,limits,'--',color='black')
axes[0].set(xlabel='Actual sales (1,000 units)', ylabel='Predicted sales (1,000 units)', title=f'Selected degree {best_degree}: held-out predictions')
axes[1].scatter(selected_test,y_test-selected_test,alpha=.8)
axes[1].axhline(0,linestyle='--',color='black')
axes[1].set(xlabel='Predicted sales (1,000 units)', ylabel='Residual: actual - prediction', title='Held-out residuals')
fig.tight_layout()
savefig('selected_model_diagnostics')
fig, ax = plt.subplots(figsize=(9,3.7))
x = np.arange(len(comparison)); width=.36
ax.bar(x-width/2,comparison.test_rmse,width,label='Test RMSE')
ax.bar(x+width/2,comparison.cv_rmse_mean,width,yerr=comparison.cv_rmse_std,capsize=3,label='CV mean +/- SD')
ax.set(xticks=x,xticklabels=comparison.model,ylabel='RMSE (1,000 units)',title='All candidates on shared observations and folds')
ax.tick_params(axis='x', labelrotation=15); ax.legend()
savefig('overall_comparison')
recommendation = f"Recommend {chosen_name} with {int(chosen.features)} features plus an intercept: CV RMSE {chosen.cv_rmse_mean:.6f} +/- {chosen.cv_rmse_std:.6f}, held-out RMSE {chosen.test_rmse:.6f} thousand units and held-out R² {chosen.test_r2:.6f}. This follows the lowest mean CV RMSE rule. Higher-order interactions make coefficients harder to interpret than the linear model. Validation SD measures fold sensitivity, not uncertainty in a causal effect. Restrict use to comparable advertising ranges; do not infer causal budget allocation or extrapolate high-degree curves. A fresh external dataset is needed for stronger deployment evidence."
display(Markdown(recommendation))
(OUT / 'recommendation.txt').write_text(recommendation, encoding='utf-8')
# Independent metric and least-squares checks, rather than reusing the scoring functions.
assert np.allclose(multiple.predict(X_test),polynomials[1].predict(X_test),atol=1e-9)
checks = []
for name,(model,features,degree,count) in models.items():
    p = predictions[predictions.model == name]
    errors = p.actual.to_numpy() - p.prediction.to_numpy()
    manual_rmse = np.sqrt(np.dot(errors,errors)/len(errors))
    manual_r2 = 1 - np.dot(errors,errors)/np.sum((p.actual-p.actual.mean())**2)
    row = comparison.set_index('model').loc[name]
    assert np.isclose(manual_rmse,row.test_rmse) and np.isclose(manual_r2,row.test_r2)
    if degree > 1:
        design = model[:-1].transform(X_train)
        test_design = model[:-1].transform(X_test)
    else:
        design, test_design = X_train[features].to_numpy(), X_test[features].to_numpy()
    beta = np.linalg.lstsq(np.column_stack([np.ones(160),design]),y_train,rcond=None)[0]
    independent_pred = np.column_stack([np.ones(40),test_design]) @ beta
    assert np.allclose(independent_pred,p.prediction.to_numpy(),rtol=1e-7,atol=1e-7)
    assert set(p.source_row_id) == set(raw.loc[test_idx,'Unnamed: 0'])
    checks.append({'model':name,'manual_metrics_match':True,'independent_lstsq_matches':True,'same_test_rows':True})
assert np.all(np.diff(poly_metrics.train_r2) >= -1e-10)
# Recompute each CV fold explicitly and verify scorer sign and summaries.
for name,degree,model,X in [('Simple',0,LinearRegression(),X_train[['TV']])] + [('Multiple' if d==1 else f'Polynomial {d}',d,m,X_train) for d,m in polynomials.items()]:
    manual = [rmse(y_train.iloc[va],clone(model).fit(X.iloc[tr],y_train.iloc[tr]).predict(X.iloc[va])) for tr,va in folds]
    assert np.allclose(manual,fold_results.loc[fold_results.model == name,'validation_rmse'])
    cvrow = cv_results.set_index('model').loc[name]
    assert np.isclose(np.mean(manual),cvrow.cv_rmse_mean) and np.isclose(np.std(manual,ddof=0),cvrow.cv_rmse_std)
table(pd.DataFrame(checks),'verification_checks')
manifest = {'python':platform.python_version(),'seed':SEED,'train_rows':160,'test_rows':40,'fold_sizes':[32]*5,
    'dataset_sha256':hashlib.sha256((ROOT/'data/Advertising.csv').read_bytes()).hexdigest(),
    'selected_degree':best_degree,'test_minimum_degree':best_test_degree,'overfitting_increases':overfit_degrees,
    'packages':{p:metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','matplotlib','seaborn','nbformat','nbclient','ipykernel','jupyterlab','python-docx','reportlab','Pillow']}}
(OUT/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('All verification checks passed. Results are saved in', OUT.name)''')
md('''## Sources and review notes
- Original assignment: `Assignment Question.docx` in the project root (all paragraphs and four tables reviewed).
- Supplied `data/Advertising.csv`; original dataset URL specified by the assignment: https://www.statlearning.com/s/Advertising.csv . The local file is used without replacement; its hash is recorded.
- Scikit-learn, cross-validation: https://scikit-learn.org/stable/modules/cross_validation.html
- Scikit-learn, polynomial features: https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html

The required test-based comparison is descriptive after CV selection. Full-data EDA was required, so the test set was not completely unseen during descriptive exploration; no choices were adapted to it. Only one split and five folds were used, so rankings and apparent overfitting thresholds are sample-dependent. No causal, significance, or deployment claims are established.''')
nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec':{'display_name':'Python (.venv)','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.14.5'}})
nbf.write(nb, ROOT / 'notebooks/sales_regression.ipynb')
print('Notebook created.')
