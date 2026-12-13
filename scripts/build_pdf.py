"""Portable PDF generation from the actual DOCX content, figures and page breaks.

Uses installed reportlab; does not require desktop Word automation.
"""
from pathlib import Path
from io import BytesIO
from xml.sax.saxutils import escape
from html import escape as html_escape
import argparse
from docx import Document
from docx.text.paragraph import Paragraph as WordParagraph
from docx.table import Table as WordTable
from docx.text.hyperlink import Hyperlink
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Image, PageBreak, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=ROOT/'report/technical_report.pdf')
args=parser.parse_args()
doc=Document(ROOT/'report/technical_report.docx')
font_dir=Path('C:/Windows/Fonts')
if (font_dir/'times.ttf').exists():
    for name,file in [('ReportTimes','times.ttf'),('ReportTimes-Bold','timesbd.ttf'),('ReportTimes-Italic','timesi.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(font_dir/file)))
    normal,bold,italic='ReportTimes','ReportTimes-Bold','ReportTimes-Italic'
else:
    normal,bold,italic='Times-Roman','Times-Bold','Times-Italic'
styles={
    'Normal':ParagraphStyle('Body',fontName=normal,fontSize=12,leading=12,spaceAfter=4),
    'Title':ParagraphStyle('Title',fontName=bold,fontSize=18,leading=20,spaceAfter=8),
    'Heading 1':ParagraphStyle('H1',fontName=bold,fontSize=15,leading=17,spaceBefore=9,spaceAfter=6,keepWithNext=True),
    'Heading 2':ParagraphStyle('H2',fontName=bold,fontSize=12,leading=14,spaceBefore=7,spaceAfter=4,keepWithNext=True),
    'Caption':ParagraphStyle('Caption',fontName=italic,fontSize=10,leading=11,spaceAfter=6),
}
table_style=ParagraphStyle('Cell',fontName=normal,fontSize=9.5,leading=10.5)
table_head=ParagraphStyle('CellHead',fontName=bold,fontSize=9.5,leading=10.5)
story=[]
def para(text,style): return Paragraph(escape(text),style)
for child in doc.element.body:
    if child.tag==qn('w:p'):
        wp=WordParagraph(child,doc)
        if wp.paragraph_format.page_break_before:
            story.append(PageBreak())
        if child.xpath('.//w:br[@w:type="page"]'):
            story.append(PageBreak()); continue
        pics=child.xpath('.//wp:inline')
        if pics:
            for pic in pics:
                extent=pic.find(qn('wp:extent'))
                width=int(extent.get('cx'))/12700
                height=int(extent.get('cy'))/12700
                embed=pic.xpath('.//a:blip')[0].get(qn('r:embed'))
                story.append(Image(BytesIO(doc.part.related_parts[embed].blob),width=width,height=height,hAlign='LEFT'))
            continue
        if not wp.text.strip():
            story.append(Spacer(1,1)); continue
        style=styles.get(wp.style.name,styles['Normal'])
        if wp.runs and all(r.font.size and r.font.size.pt==9 for r in wp.runs):
            style=ParagraphStyle('Reference',parent=styles['Normal'],fontSize=9,leading=10,spaceAfter=3)
        if wp.hyperlinks:
            content=''
            for item in wp.iter_inner_content():
                if isinstance(item,Hyperlink) and item.url:
                    content += f'<link href="{html_escape(item.url,quote=True)}" color="#174A70">{escape(item.text)}</link>'
                else:
                    content += escape(item.text)
            story.append(Paragraph(content,style))
        else:
            story.append(para(wp.text,style))
    elif child.tag==qn('w:tbl'):
        wt=WordTable(child,doc)
        values=[[para(c.text,table_head if i==0 else table_style) for c in row.cells] for i,row in enumerate(wt.rows)]
        t=Table(values,colWidths=[468/len(values[0])]*len(values[0]),repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EBEF')),
                              ('GRID',(0,0),(-1,-1),.4,colors.HexColor('#D9D9D9')),('LEFTPADDING',(0,0),(-1,-1),4),
                              ('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
        story.append(t)
def furniture(canvas,document):
    canvas.saveState()
    canvas.setFont(normal,9)
    canvas.drawString(72,759,doc.sections[0].header.paragraphs[0].text)
    canvas.drawCentredString(306,34,f'Page {document.page}')
    canvas.restoreState()
pdf=SimpleDocTemplate(str(args.output),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,
    title=doc.core_properties.title,author='',subject='Statistical analysis of advertising expenditure and sales')
pdf.build(story,onFirstPage=furniture,onLaterPages=furniture)
print('PDF generated from DOCX content without desktop automation.')
