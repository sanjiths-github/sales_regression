"""Build the report and review documents from executed notebook artifacts."""
from pathlib import Path
import json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results'
manifest = json.loads((R/'run_manifest.json').read_text())
metrics = pd.read_csv(R/'model_comparison.csv')
cv = pd.read_csv(R/'cross_validation_summary.csv')
stats = pd.read_csv(R/'descriptive_statistics.csv').rename(columns={'Unnamed: 0':'Variable'})
corr = pd.read_csv(R/'correlation_matrix.csv').rename(columns={'Unnamed: 0':'Variable'})
coeff = pd.read_csv(R/'linear_coefficients.csv')
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
sec.header_distance = sec.footer_distance = Inches(.45)
for name in ['Normal','Title','Heading 1','Heading 2','Caption','Header','Footer']:
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.color.rgb = RGBColor(0,0,0)
    style.element.get_or_add_rPr().rFonts.set(qn('w:ascii'),'Times New Roman')
    style.element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'),'Times New Roman')
    fonts=style.element.get_or_add_rPr().rFonts
    for attribute in list(fonts.attrib):
        if attribute.endswith('Theme'):
            del fonts.attrib[attribute]
doc.styles['Normal'].font.size = Pt(12)
doc.styles['Normal'].paragraph_format.line_spacing = 1.0
doc.styles['Normal'].paragraph_format.space_after = Pt(4)
for name,size in [('Title',18),('Heading 1',15),('Heading 2',12),('Caption',10)]:
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].paragraph_format.space_after = Pt(6)
doc.styles['Heading 1'].paragraph_format.space_before = Pt(10)
doc.styles['Caption'].font.bold = False
doc.styles['Caption'].font.italic = True
for b in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'): b.set(qn('w:val'),'nil')
header = sec.header.paragraphs[0]
header.text = 'Sales prediction from advertising expenditure'
header.runs[0].font.size = Pt(9)
footer = sec.footer.paragraphs[0]; footer.alignment=1
footer.add_run('Page ')
field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
doc.core_properties.author = ''
doc.core_properties.last_modified_by = ''
REPORT_TITLE = 'Sales Prediction from Advertising Expenditure'
doc.core_properties.title = REPORT_TITLE
doc.core_properties.subject = 'Executed statistical analysis and model selection draft'
doc.core_properties.comments = 'Prepared with AI assistance for independent student review.'
def p(text): doc.add_paragraph(text)
def h(text): doc.add_heading(text,1)
def page(title):
    heading=doc.add_heading(title,1)
    heading.paragraph_format.page_break_before=True
def fig(name, caption, width=6.2):
    doc.add_picture(str(R/(name+'.png')),width=Inches(width))
    doc.paragraphs[-1].paragraph_format.space_after=Pt(0)
    doc.paragraphs[-1].paragraph_format.keep_with_next=True
    doc.add_paragraph(caption,'Caption')
def table(frame, labels=None, digits=4):
    frame = frame.copy()
    if labels: frame.columns = labels
    t = doc.add_table(rows=1,cols=len(frame.columns)); t.autofit=False
    for c,label in zip(t.rows[0].cells, frame.columns): c.text=str(label)
    header_prop = t.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement('w:tblHeader'); header_prop.append(repeat)
    for row in frame.itertuples(index=False,name=None):
        for c,val in zip(t.add_row().cells,row):
            c.text = f'{val:.{digits}f}' if isinstance(val,float) else str(val)
    for i,row in enumerate(t.rows):
        for j,c in enumerate(row.cells):
            c.width=Inches(6.5/len(frame.columns))
            tcpr=c._tc.get_or_add_tcPr()
            borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                b=OxmlElement('w:'+edge); b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'4'); b.set(qn('w:color'),'D9D9D9'); borders.append(b)
            tcpr.append(borders)
            if i==0:
                shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'E7EBEF'); tcpr.append(shade)
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(3); para.paragraph_format.space_before=Pt(3)
                para.paragraph_format.line_spacing=1.0
                if i>0:
                    try: float(c.text); para.alignment=2
                    except ValueError: para.alignment=0
                for run in para.runs:
                    run.font.size=Pt(9.5); run.bold=(i==0)
        trpr=row._tr.get_or_add_trPr(); trpr.append(OxmlElement('w:cantSplit'))
    spacer=doc.add_paragraph()
    spacer.paragraph_format.space_after=Pt(0)
    spacer.paragraph_format.line_spacing=Pt(1)
    spacer.add_run(' ').font.size=Pt(1)

def reference(number, organisation, title, url=None, note=''):
    paragraph=doc.add_paragraph()
    paragraph.paragraph_format.space_after=Pt(3)
    paragraph.paragraph_format.line_spacing=1.0
    run=paragraph.add_run(f'[{number}] {organisation}. ')
    run.font.size=Pt(9)
    if url:
        relationship=doc.part.relate_to(url,RT.HYPERLINK,is_external=True)
        link=OxmlElement('w:hyperlink'); link.set(qn('r:id'),relationship)
        link_run=OxmlElement('w:r'); properties=OxmlElement('w:rPr')
        fonts=OxmlElement('w:rFonts'); fonts.set(qn('w:ascii'),'Times New Roman'); fonts.set(qn('w:hAnsi'),'Times New Roman'); properties.append(fonts)
        size=OxmlElement('w:sz'); size.set(qn('w:val'),'18'); properties.append(size)
        colour=OxmlElement('w:color'); colour.set(qn('w:val'),'174A70'); properties.append(colour)
        link_run.append(properties); text=OxmlElement('w:t'); text.text=title; link_run.append(text); link.append(link_run); paragraph._p.append(link)
    else:
        paragraph.add_run(title).font.size=Pt(9)
    paragraph.add_run('. '+note).font.size=Pt(9)

doc.add_paragraph(REPORT_TITLE,'Title')
p('A comparison of linear and polynomial regression with cross-validation')
p('Technical report draft, 13 December 2026')
h('Abstract')
p('This study compares TV-only regression, multiple linear regression and polynomial degrees 1–5 for predicting sales from three advertising channels. A fixed 80:20 split and training-only five-fold cross-validation separate model selection from final evaluation. Degree 2 achieves the lowest mean validation RMSE (0.6759 thousand units), with held-out RMSE 0.6426 and R² 0.9869. Degree 3 performs better on this test split, but its CV error is slightly higher. Degrees 4 and 5 show increasing overfitting. Degree 2 is recommended under the specified selection rule, with nine features and a complexity advantage over higher orders.')
h('Data and methodology')
p('The supplied Advertising.csv contains 200 observations and is attributed to the Introduction to Statistical Learning resources [1]. Spending is measured in thousands of dollars and sales in thousands of units. The sequential index is excluded. There are no missing or negative measurements and no duplicate observations. All rows are retained. The analysis follows the supplied assignment brief [5]; all figures and tables are calculated from its local CSV.')
p('One shuffled split with random_state=42 assigns 160 rows to training and 40 to testing. Five shuffled training folds use the same seed, with 128 fitting and 32 validation rows per fold. Each polynomial Pipeline contains input standardization, PolynomialFeatures, expanded-term standardization and ordinary least squares [2, 3]. All preprocessing is fitted within each fold [4].')
table(pd.read_csv(R/'polynomial_feature_counts.csv'),['Polynomial degree','Predictors excluding intercept'],digits=0)
p('The minimum mean validation RMSE determines the degree before test predictions are computed. Full-data exploratory plots are descriptive and do not guide tuning. The required test-based comparison is reported retrospectively.')

page('1. Exploratory data analysis')
p('Table 1 reports sample standard deviation (ddof=1). All variables have nonnegative observed ranges. The target mean is 14.0225 thousand units, with standard deviation 5.2175. TV spending varies most in absolute dollar terms.')
table(stats,['Variable','Mean','Sample SD','Minimum','Maximum'])
p('Table 1. Descriptive statistics for all 200 supplied observations. Spending is in $1,000; sales is in 1,000 units.')
h('First ten observations')
table(pd.read_csv(R/'first_10_observations.csv'),['TV','Radio','Newspaper','Sales'],digits=1)
p('Table 2. The first ten measurement rows, in the original order. The CSV row identifier is deliberately omitted from modeling. The notebook displays these observations and verifies the identifier sequence before removing it.')
h('Interpreting the data')
p('The records contain no experimental assignment, time-order information or causal controls. They support prediction within a comparable setting, but cannot establish how a budget intervention would change sales. Unusual spending values are retained because no evidence identifies them as recording errors.')

page('Exploratory analysis: correlations and channel relationships')
fig('correlation_heatmap','Figure 1. Pearson correlation matrix; all 200 observations.',width=3.6)
fig('channel_scatterplots','Figure 2. Channel spending versus sales. Lines are descriptive marginal linear fits.',width=6.3)
p('TV has the strongest linear association with sales (r=0.782), followed by radio (0.576) and newspaper (0.228). The maximum pairwise input correlation is radio–newspaper, 0.354; none is strongly pairwise correlated. Low pairwise correlations do not rule out all multicollinearity after polynomial expansion.')
p('The scatterplots suggest that a single additive straight-line model may be incomplete, but do not establish curvature or interaction by themselves. The substantial CV improvement from degree 1 to degree 2 later provides predictive evidence for joint nonlinear terms; it does not identify a causal mechanism.')

page('2. Simple and multiple linear regression')
p('Both models are ordinary least squares fitted on the same 160 rows. RMSE = sqrt(mean((observed − predicted)²)), in 1,000 units. R² = 1 − SSE/SST measures improvement over predicting the evaluation-set mean; it can be negative on unseen data. Training and testing use their own target means for SST.')
linear = metrics[metrics.degree<=1][['model','train_r2','test_r2','train_rmse','test_rmse']]
table(linear,['Model','Train R²','Test R²','Train RMSE','Test RMSE'])
p('Table 3. Linear-model performance on the common 160/40 split.')
table(coeff,['Model','Term','Coefficient'],digits=6)
p('Table 4. Coefficients in the original expenditure and sales units.')
p('The TV-only equation is sales = 7.119638 + 0.046530 × TV. An additional $1,000 in TV spend is associated with 0.04653 thousand predicted sales units (about 46.5 units). This is a marginal association because other advertising channels are omitted.')
p('The multiple equation is sales = 2.979067 + 0.044730 × TV + 0.189195 × radio + 0.002761 × newspaper. Holding other included channels fixed, another $1,000 is associated with about 44.7, 189.2 and 2.8 sales units, respectively. Coefficients are not p-values or causal effects. The intercept predicts sales at zero included expenditure and warrants caution at this boundary.')
p('Adding radio and newspaper reduces test RMSE from 3.1945 to 1.7816, an improvement of 44.2% on this split. More inputs need not improve generalization: irrelevant terms can increase estimation variance. The higher-degree models below illustrate this trade-off. Newspaper’s small conditional coefficient also shows why its marginal correlation with sales cannot be interpreted as its contribution after controlling for the other channels.')

page('3–4. Polynomial complexity and overfitting')
p('PolynomialFeatures includes every main effect, power and interaction through degree p, with no duplicate bias column. Degree 2 contains TV, radio, newspaper, their three squares and the three pairwise products. Degree 1 is equivalent to multiple linear regression. Standardization improves numerical conditioning while preserving the polynomial function space.')
poly = metrics[metrics.degree>0][['degree','features','train_r2','test_r2','train_rmse','test_rmse']]
table(poly,['Degree','Features','Train R²','Test R²','Train RMSE','Test RMSE'])
p('Table 5. Complexity and fit; 3, 9, 19, 34 and 55 features exclude the intercept.')
fig('model_complexity','Figure 3. Training and held-out RMSE and R² against polynomial degree.',width=6.3)
p('Training R² increases monotonically from 0.8957 to 0.9976 because each nested polynomial model can reproduce the lower-degree fit and least squares minimizes training SSE. Test R² rises through degree 3 (0.9907), falls at degree 4 (0.9804) and becomes negative at degree 5 (−1.4237). There is no corresponding guarantee for unseen observations.')
p('Overfitting becomes evident at degree 4: training RMSE drops from 0.4648 to 0.3684 while test RMSE rises from 0.5427 to 0.7861. Degree 5 amplifies the gap: training RMSE is 0.2505 but test RMSE is 8.7465. Its negative R² is worse than predicting the test-set mean. That mean is a retrospective reference, not a deployable fitted baseline.')
p('If one selected using only the test set, degree 3 would win. This observation answers the assignment’s diagnostic question; it does not change the final CV-selected degree 2. The overfitting threshold is specific to these observations, rather than an inherent property of degree 4.')

page('5. Five-fold cross-validation and selection')
p('CV uses only the 160 training observations and the same five splits for all candidates. Each fold refits a fresh complete Pipeline, including both scalers and polynomial expansion. Validation rows never contribute to fitting.')
table(cv[cv.degree>0][['degree','cv_rmse_mean','cv_rmse_std']],['Degree','Mean validation RMSE','Fold SD (ddof=0)'])
p('Table 6. Arithmetic mean of five validation RMSE values and population SD across folds. Each fold validates 32 observations. Fold-level values and membership are saved in results/.')
fig('cross_validation_error','Figure 4. Mean fold RMSE with ± one fold SD; error bars are not confidence intervals.',width=4.8)
p('The rule p* = arg min mean validation RMSE selects degree 2 (0.675898), versus 0.682031 for degree 3. The difference of 0.006132 thousand units does not establish statistical significance. Degree 2 also uses nine rather than nineteen features.')
p('CV selects degree 2; the test-only minimum is degree 3. Sample variation can change rankings. Degree 5 has fold SD 3.0843, larger than its mean 2.1896, indicating pronounced fold sensitivity. SD describes dispersion, not a standard error from independent experiments.')
p('Repeated test-based choices adapt decisions to test noise and bias evaluation optimistically [4]. The CV choice is therefore retained. The required all-model test comparison is retrospective, with no subsequent tuning.')

page('6. Overall model comparison')
p('Table 7 compares all distinct candidates on exactly the same observations. Multiple regression is also polynomial degree 1, so it is listed once. CV values for every row use the same training folds. RMSE is measured in thousands of sales units throughout.')
table(metrics[['model','train_r2','test_r2','test_rmse','cv_rmse_mean']],['Model','Train R²','Test R²','Test RMSE','CV RMSE'])
p('Table 7. Final comparison in the assignment’s requested format. Training RMSE and CV SD are reported in Tables 3, 5 and 6; the complete combined CSV contains every metric.')
fig('overall_comparison','Figure 5. Held-out RMSE versus mean training CV RMSE, with CV fold SD.',width=5.8)
p('Degree 2 reduces test RMSE by 63.9% relative to multiple linear regression and has the lowest CV mean. Degree 3 reduces test RMSE further to 0.5427 on this particular split, but its CV mean is slightly higher and it more than doubles the number of expanded predictors. Degrees 4 and 5 increase complexity without supporting generalization performance.')
p('The TV-only model has the largest CV error among the simple baseline and degrees 1–4. Multiple linear regression offers directly interpretable, constant channel slopes. Degree 2 predicts more accurately here, but its main effects must be interpreted together with squares and interactions. Its marginal channel effects vary with the spending profile, so a single coefficient cannot summarize a channel’s contribution.')

page('Conclusion, limitations and reproducibility')
fig('selected_model_diagnostics','Figure 6. Degree-2 held-out predictions and residuals (actual minus predicted).',width=5.5)
p('Degree 2 is recommended under the minimum mean CV RMSE criterion. Its validation error is only 0.0061 thousand units below degree 3, so the ranking is not statistically conclusive. Its nine features nevertheless offer a useful complexity advantage, while avoiding the deterioration observed at degrees 4 and 5.')
p('The residual plot identifies remaining prediction errors without establishing normality or constant variance. One split and five folds limit the stability of the ranking. Full-data EDA was required, but did not guide tuning. Predictions should be restricted to comparable spending ranges; independent company data are needed to assess transferability. These observational results do not establish causal advertising returns.')
doc.add_heading('Reproducibility',2)
p('The executed notebook records package versions, source hash and split/fold membership. Independent least-squares predictions and residual-based metrics agree with the reported calculations. All code cells completed successfully. The supplied CSV was not independently matched to a fresh remote download.')
doc.add_heading('AI assistance and student review',2)
p('OpenAI ChatGPT/Codex assisted with analysis code, figures, report drafting and revision. Numerical outputs were checked programmatically. The student must independently review the work and confirm permitted use and the required disclosure before submission. No university-specific policy was supplied, so compliance with institutional rules has not been established.')
doc.add_heading('References',2)
reference(1,'An Introduction to Statistical Learning','Resources: Advertising dataset','https://www.statlearning.com/resources-python', 'n.d. Accessed 13 December 2026; supplied local CSV used.')
reference(2,'Scikit-learn developers','PolynomialFeatures','https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html','Documentation, version 1.10. Accessed 13 December 2026.')
reference(3,'Scikit-learn developers','Pipelines and composite estimators','https://scikit-learn.org/stable/modules/compose.html','Documentation, version 1.10. Accessed 13 December 2026.')
reference(4,'Scikit-learn developers','Cross-validation: evaluating estimator performance','https://scikit-learn.org/stable/modules/cross_validation.html','Documentation, version 1.10. Accessed 13 December 2026.')
reference(5,'Course assignment brief','Assignment Question.docx',note='Undated; supplied with the project. Institution and author not identified.')
draft_path=ROOT/'report/technical_report.build.docx'
doc.save(draft_path)
draft_path.replace(ROOT/'report/technical_report.docx')

# Save the complete original brief in reading order, including table positions.
source=Document(ROOT/'Assignment Question.docx')
extracted=['# Original assignment extraction','', 'Extracted verbatim from all body paragraphs and tables, in document order.','']
from docx.text.paragraph import Paragraph
from docx.table import Table
for child in source.element.body:
    if child.tag==qn('w:p'): extracted.append(Paragraph(child,source).text)
    elif child.tag==qn('w:tbl'):
        extracted.extend(' | '.join(c.text for c in row.cells) for row in Table(child,source).rows)
(R/'assignment_requirements_extracted.md').write_text('\n\n'.join(extracted),encoding='utf-8')

requirements=['# Exact direct dependencies from the existing verified environment.', '# Python 3.14.5 was used; no environment recreation is required.']
requirements += [f'{name}=={version}' for name,version in manifest['packages'].items()]
(ROOT/'requirements.txt').write_text('\n'.join(requirements)+'\n',encoding='utf-8')
print('Report DOCX, source extraction and requirements created from actual outputs.')
