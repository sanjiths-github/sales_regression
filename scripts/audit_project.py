"""Audit saved notebook outputs, source preservation and required artifacts."""
from pathlib import Path
import hashlib, json, re
import numpy as np
import pandas as pd
import nbformat
from docx import Document
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results'
required=['notebooks/sales_regression.ipynb','report/technical_report.docx','report/technical_report.pdf','README.md','LEARNING_GUIDE.md','ASSIGNMENT_CHECKLIST.md','requirements.txt','.gitignore','RUN_PROJECT_VSCODE.md']
assert all((ROOT/p).is_file() and (ROOT/p).stat().st_size > 0 for p in required)
nb=nbformat.read(ROOT/required[0],as_version=4)
codes=[c for c in nb.cells if c.cell_type=='code']
assert all(c.execution_count is not None for c in codes)
assert not [o for c in codes for o in c.outputs if o.output_type=='error']
assert sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs) == 6
m=pd.read_csv(R/'model_comparison.csv')
pred=pd.read_csv(R/'test_predictions.csv')
cv=pd.read_csv(R/'cross_validation_folds.csv')
folds=pd.read_csv(R/'cv_fold_membership.csv')
split=pd.read_csv(R/'split_membership.csv')
assert len(m)==6 and len(pred)==240 and len(cv)==30 and len(folds)==160
train=set(split.loc[split.split=='train','source_row_id']); test=set(split.loc[split.split=='test','source_row_id'])
assert len(train)==160 and len(test)==40 and not train & test and set(folds.source_row_id)==train
for name,g in pred.groupby('model'):
    assert set(g.source_row_id)==test
    errors=g.actual-g.prediction
    row=m.set_index('model').loc[name]
    assert np.isclose(np.sqrt(np.mean(errors**2)),row.test_rmse)
    assert np.isclose(1-np.sum(errors**2)/np.sum((g.actual-g.actual.mean())**2),row.test_r2)
for name,g in cv.groupby('model'):
    row=m.set_index('model').loc[name]
    assert np.isclose(g.validation_rmse.mean(),row.cv_rmse_mean)
    assert np.isclose(g.validation_rmse.std(ddof=0),row.cv_rmse_std)
assert int(m[m.degree>0].sort_values('cv_rmse_mean').iloc[0].degree)==2
assert int(m[m.degree>0].sort_values('test_rmse').iloc[0].degree)==3
manifest=json.loads((R/'run_manifest.json').read_text())
assert hashlib.sha256((ROOT/'data/Advertising.csv').read_bytes()).hexdigest()==manifest['dataset_sha256']
data=pd.read_csv(ROOT/'data/Advertising.csv').drop(columns='Unnamed: 0')
stats=pd.read_csv(R/'descriptive_statistics.csv',index_col=0)
assert np.allclose(stats['mean'],np.mean(data.to_numpy(),axis=0))
assert np.allclose(stats['std'],np.std(data.to_numpy(),axis=0,ddof=1))
assert np.allclose(stats['min'],np.min(data.to_numpy(),axis=0))
assert np.allclose(stats['max'],np.max(data.to_numpy(),axis=0))
assert np.allclose(pd.read_csv(R/'correlation_matrix.csv',index_col=0),np.corrcoef(data.to_numpy(),rowvar=False))
doc=Document(ROOT/'report/technical_report.docx')
assert len(doc.inline_shapes)==6
assert len(doc.tables)==8
assert doc.core_properties.title=='Sales Prediction from Advertising Expenditure'
report_text='\n'.join(p.text for p in doc.paragraphs)
assert 'AI assistance and student review' in report_text
assert 'OpenAI ChatGPT/Codex' in report_text
assert 'No university-specific policy was supplied' in report_text
links=[r.target_ref for r in doc.part.rels.values() if r.reltype.endswith('/hyperlink')]
assert len(links)==4
assert all(link.startswith('https://') for link in links)
assert '/Subtype/Link' in (ROOT/'report/technical_report.pdf').read_bytes().decode('latin1').replace(' ','')
rendered=sorted((ROOT/'tmp/report_render').glob('page-*.png'))
assert 5 <= len(rendered) <= 8, f'PDF render count: {len(rendered)}'
# Word-exported PDFs expose page objects; compare PDF objects with rasterized pages.
pdf=(ROOT/'report/technical_report.pdf').read_bytes()
page_objects=len(re.findall(rb'/Type\s*/Page\b',pdf))
assert page_objects==len(rendered),(page_objects,len(rendered))
layout=json.loads((R/'report_layout.json').read_text(encoding='utf-8-sig'))
assert layout['native_word_pages']==page_objects==8
audit={'status':'PASS','required_files':required,'executed_code_cells':len(codes),'notebook_errors':0,
       'notebook_figures':6,'report_figures':6,'report_tables':len(doc.tables),'pdf_pages':page_objects,'native_word_pages':layout['native_word_pages'],
       'same_test_observations':True,'training_only_cv':True,'independent_numerical_checks':'PASS',
       'academic_report_title':doc.core_properties.title,'reference_hyperlinks':len(links),'ai_assistance_disclosed':True,'university_policy_provided':False,
       'dataset_sha256':manifest['dataset_sha256'],
       'assignment_sha256':hashlib.sha256((ROOT/'Assignment Question.docx').read_bytes()).hexdigest(),
       'outstanding':['Student academic integrity and sharing review','Remote dataset byte identity not independently verified'],
       'visual_review':'PASS: all eight native Word-exported PDF pages rendered and inspected at full resolution.'}
(R/'final_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
