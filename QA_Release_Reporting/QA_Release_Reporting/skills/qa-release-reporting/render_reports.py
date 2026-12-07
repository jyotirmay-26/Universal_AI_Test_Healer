"""Render evidence-backed QA dashboard PDFs from an agent-created JSON document.
No test execution, network access, or business decision logic is performed here.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Flowable, KeepTogether)

FONTS = Path(reportlab.__file__).resolve().parent / "fonts"
pdfmetrics.registerFont(TTFont("QA-Regular", str(FONTS / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("QA-Bold", str(FONTS / "VeraBd.ttf")))

HERE = Path(__file__).resolve().parent
LAYOUT = json.loads((HERE / "templates/layout.json").read_text(encoding="utf-8"))
NAVY = colors.HexColor("#17324D")
TEAL = colors.HexColor("#087F8C")
PALE = colors.HexColor("#EAF2F5")
GRAY = colors.HexColor("#536879")
WHITE = colors.white
WIDTH = A4[0] - 108

def para(value, size=10, bold=False, color=NAVY, leading=None):
    text = escape(str(value)).replace("\n", "<br/>")
    return Paragraph(text, ParagraphStyle("p", fontName="QA-Bold" if bold else "QA-Regular",
                    fontSize=size, leading=leading or size*1.28, textColor=color,
                    wordWrap="CJK", splitLongWords=1))

def heading(label):
    return [Spacer(1, 13), para(label, 12, True, TEAL), Spacer(1, 7)]

class Bars(Flowable):
    def __init__(self, metrics, unit, maximum):
        super().__init__()
        self.metrics, self.unit, self.maximum = metrics, unit, maximum
        self.width = WIDTH
        self.rows = []
        for m in metrics:
            label = para(m["label"], 8.5)
            _, h = label.wrap(124, 1000)
            self.rows.append((label, max(23, h+6)))
        self.height = sum(h for _, h in self.rows)
    def draw(self):
        c = self.canv
        top = self.height
        for m, (label, row_h) in zip(self.metrics,self.rows):
            y = top - row_h/2 - 4.5
            _, h = label.wrap(124, 1000)
            label.drawOn(c, 3, y + 4.5 - h/2)
            top -= row_h
            x, w = 131, self.width - 200
            c.setFillColor(PALE); c.rect(x, y, w, 9, fill=1, stroke=0)
            value = m["value"]
            if value is not None:
                c.setFillColor(TEAL)
                c.rect(x, y, w * value / self.maximum, 9, fill=1, stroke=0)
            display = "N/A" if value is None else f"{value:g}{self.unit}"
            c.setFont("QA-Regular", 8.5); c.setFillColor(NAVY)
            c.drawString(x+w+7, y+1, display)

class Flow(Flowable):
    def __init__(self, steps):
        super().__init__(); self.steps=steps; self.width=WIDTH; self.height=39
    def draw(self):
        c=self.canv; gap=23; bw=(self.width-2*gap)/3
        for i,label in enumerate(self.steps):
            x=i*(bw+gap)
            c.setFillColor(PALE); c.setStrokeColor(TEAL)
            c.roundRect(x, 3, bw, 32, 6, fill=1, stroke=1)
            p=Paragraph(escape(label),ParagraphStyle("flow",fontName="QA-Regular",fontSize=9,leading=11,textColor=NAVY,alignment=1)); _,h=p.wrap(bw-12,30); p.drawOn(c,x+6,19-h/2)
            if i<2:
                a=x+bw; b=a+gap-4
                c.line(a,19,b,19); path=c.beginPath(); path.moveTo(b,19); path.lineTo(b-5,22); path.lineTo(b-5,16);path.close()
                c.setFillColor(TEAL);c.drawPath(path,fill=1,stroke=0)

def validate(payload, ids=None):
    ids = list(LAYOUT) if ids is None else ids
    if not isinstance(payload,dict): raise ValueError("Input must be a JSON object.")
    if payload.get("state") not in ("DRAFT","VERIFIED EVIDENCE","SAMPLE DATA"):
        raise ValueError("state must be DRAFT, VERIFIED EVIDENCE or SAMPLE DATA")
    for key in ("project","release","build","run_id","environment","report_date"):
        if not isinstance(payload.get(key),str) or not payload[key].strip() or len(payload[key])>150:
            raise ValueError(f"Missing metadata: {key}; use NOT AVAILABLE if unknown")
    reports=payload.get("reports")
    if not isinstance(reports,dict) or set(reports)!=set(ids):
        raise ValueError("Input report IDs must exactly match requested IDs")
    for rid,r in reports.items():
        if not isinstance(r,dict): raise ValueError(f"{rid}: report must be an object")
        k=r.get("kpis")
        if not isinstance(k,list) or len(k)!=3 or not all(isinstance(x,(str,int,float)) and not isinstance(x,bool) for x in k):
            raise ValueError(f"{rid}: exactly three display KPI values required")
        ms=r.get("metrics")
        if not isinstance(ms,list) or len(ms)>100:
            raise ValueError(f"{rid}: metrics must be a list (max 100; aggregate with traceability)")
        unit=r.get("unit","")
        if not isinstance(unit,str) or len(unit)>12: raise ValueError(f"{rid}: invalid unit")
        maximum=r.get("scale_max")
        if maximum is not None and (isinstance(maximum,bool) or not isinstance(maximum,(int,float)) or not math.isfinite(maximum) or maximum<=0):
            raise ValueError(f"{rid}: scale_max must be positive")
        for m in ms:
            if not isinstance(m,dict) or not isinstance(m.get("label"),str) or not m["label"].strip() or len(m["label"])>80: raise ValueError(f"{rid}: metric label missing")
            v=m.get("value")
            if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (maximum is not None and v>maximum)):
                raise ValueError(f"{rid}: invalid bar value")
        rows=r.get("rows")
        if not isinstance(rows,list) or any(not isinstance(row,list) or len(row)!=len(LAYOUT[rid]["columns"]) or any(not isinstance(x,(str,int,float)) or isinstance(x,bool) for x in row) for row in rows):
            raise ValueError(f"{rid}: table rows must match template column count")
        for key in ("decision","evidence"):
            if not isinstance(r.get(key),str) or not r[key].strip(): raise ValueError(f"{rid}: missing {key}")

def story(payload, rid):
    d=LAYOUT[rid]; r=payload["reports"][rid]
    out=[para(f"QA RELEASE ASSURANCE / REPORT {rid} / {payload['state']}",8.5,True,GRAY), Spacer(1,16),
         para(d["title"],24,True), Spacer(1,6), para(d["subtitle"],10,color=GRAY),
         Spacer(1,8),para(f"Build: {payload['build']}  |  Run: {payload['run_id']}  |  Environment: {payload['environment']}  |  Date: {payload['report_date']}",8,color=GRAY),Spacer(1,12)]
    cards=Table([[ [para(label,9,color=GRAY),Spacer(1,10),para(value,19,True)] for label,value in zip(d["kpis"],r["kpis"]) ]],
                colWidths=[WIDTH/3]*3)
    cards.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("VALIGN",(0,0),(-1,-1),"TOP"),
        ("TOPPADDING",(0,0),(-1,-1),10),("BOTTOMPADDING",(0,0),(-1,-1),12),("LEFTPADDING",(0,0),(-1,-1),9)]))
    out += [cards]+heading("Metric snapshot")
    if r["metrics"]:
        maximum=r.get("scale_max") or max([1]+[m["value"] for m in r["metrics"] if m.get("value") is not None])
        for i in range(0,len(r["metrics"]),5):
            out.append(Bars(r["metrics"][i:i+5],r.get("unit",""),maximum))
    else:
        out.append(para("NOT AVAILABLE - no measured metrics supplied.",10,color=GRAY))
    out += heading("Process flow")+[Flow(d["flow"])]
    out += heading("Detailed evidence")
    rows=r["rows"]
    if rows:
        values=[[para(x,8.5,True,WHITE) for x in d["columns"]]]+[[para(x,8.5) for x in row] for row in rows]
        table=Table(values,colWidths=[WIDTH*w for w in d["widths"]],repeatRows=1,splitByRow=1,splitInRow=1)
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[PALE,WHITE]),("VALIGN",(0,0),(-1,-1),"TOP"),
            ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
            ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6)]))
        out.append(table)
    else:
        out.append(para("NOT AVAILABLE - no evidence rows supplied.",10,color=GRAY))
    out += [KeepTogether(heading("Decision / interpretation")+[para(r["decision"],10),Spacer(1,7),para("Evidence: "+r["evidence"],8,color=GRAY)])]
    return out

def render(payload, ids, destination):
    def footer(canvas, doc):
        canvas.setStrokeColor(TEAL);canvas.line(48,38,A4[0]-48,38)
        footer_text=f"{payload['project']} | {payload['release']} | QA reporting pack"
        if len(footer_text)>125: footer_text=footer_text[:122]+"..."
        p=para(footer_text,8,color=GRAY)
        _,h=p.wrap(WIDTH-26,27);p.drawOn(canvas,48,32-h)
        canvas.setFillColor(GRAY);canvas.setFont("QA-Regular",8)
        canvas.drawRightString(A4[0]-48,24,str(doc.page))
    doc=SimpleDocTemplate(str(destination),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=54,
                          title="QA Release Assurance",author="QA Release Reporting Agent")
    items=[]
    for i,rid in enumerate(ids):
        if i: items.append(PageBreak())
        items.extend(story(payload,rid))
    doc.build(items,onFirstPage=footer,onLaterPages=footer)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True,type=Path,help="Agent-generated JSON (not an example for live release)")
    p.add_argument("--output-dir",required=True,type=Path)
    p.add_argument("--reports", nargs="+", choices=list(LAYOUT), help="Optional subset; default all nine")
    p.add_argument("--allow-sample",action="store_true",help="Explicitly permit SAMPLE DATA preview")
    args=p.parse_args()
    payload=json.loads(args.input.read_text(encoding="utf-8"),parse_constant=lambda s: (_ for _ in ()).throw(ValueError("Invalid JSON number: "+s)))
    ids=sorted(set(args.reports or LAYOUT))
    validate(payload, ids)
    if payload["state"]=="SAMPLE DATA" and not args.allow_sample: p.error("Sample input requires --allow-sample")
    args.output_dir.mkdir(parents=True,exist_ok=True)
    names=[LAYOUT[i]["filename"]+".pdf" for i in ids]
    pack_name="QA_Release_Reporting_Pack.pdf" if len(ids)==9 else "QA_Selected_Reports_Pack.pdf"
    if len(ids)>1: names.append(pack_name)
    if any((args.output_dir/n).exists() for n in names): p.error("Output PDFs already exist; select a new output directory")
    for i in ids:
        render(payload,[i],args.output_dir/(LAYOUT[i]["filename"]+".pdf"))
    if len(ids)>1: render(payload,ids,args.output_dir/pack_name)
    print(f"Created {len(names)} PDFs in {args.output_dir}")

if __name__=="__main__": main()
