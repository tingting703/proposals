from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

path="/sessions/admiring-exciting-babbage/mnt/workspace/ClinAgent/ClinSpec_Failure_Corpus.xlsx"
wb=load_workbook(path)
N=131  # data rows 2..131 (130 failures)
A=lambda **k: Font(name="Arial", **k)
thin=Side(style="thin",color="D9D9D9"); border=Border(thin,thin,thin,thin)
HFILL=PatternFill("solid",start_color="1F4E78"); HFONT=A(bold=True,color="FFFFFF",size=10)
STAGE_COLORS={"Context":"DDEBF7","Retrieve":"E2EFDA","Plan":"FFF2CC","Act":"FCE4D6","Reflect":"EDE7F6"}

if "Corpus Statistics" in wb.sheetnames: del wb["Corpus Statistics"]
s=wb.create_sheet("Corpus Statistics", 1)
row=[1]
def put(r,c,v,font=None,fill=None,wrap=True,center=False,numfmt=None):
    cell=s.cell(row=r,column=c,value=v)
    cell.font=font or A(size=10)
    if fill: cell.fill=PatternFill("solid",start_color=fill)
    cell.alignment=Alignment(wrap_text=wrap,vertical="center",horizontal="center" if center else "left")
    if numfmt: cell.number_format=numfmt
    return cell
def hdr(r,labels,widths=None):
    for i,l in enumerate(labels,1):
        c=s.cell(row=r,column=i,value=l); c.fill=HFILL; c.font=HFONT
        c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); c.border=border
    s.row_dimensions[r].height=28
def block_border(r0,r1,c0,c1):
    for r in range(r0,r1+1):
        for c in range(c0,c1+1): s.cell(row=r,column=c).border=border

r=1
put(r,1,"ClinSpec Phase-A Corpus — Statistics",A(bold=True,size=14)); r+=1
put(r,1,"How much was screened, how much contained failures, and how the 130 failures distribute.",A(italic=True,size=10)); r+=2

# ---- 1. Screening funnel ----
put(r,1,"1. Screening funnel (discovery → contribution)",A(bold=True,size=12)); r+=1
hdr(r,["Stage of screening","Count","Notes"]); r+=1
funnel=[
 ["Literature/search queries run (Consensus, PubMed, Web)","~11","Surfaced 100+ candidate papers; PubMed alone returned 59,077 hits, top ~30 screened"],
 ["Candidate papers/records reviewed","60+","Across benchmark, eval, deployment, and case-report literature"],
 ["GitHub repositories scanned","3","MedAgentBench, AgentClinic, EHRAgent"],
 ["GitHub issues screened","9","All in AgentClinic; MedAgentBench & EHRAgent had none usable"],
 ["GitHub issues documenting a model/clinical failure","1","AgentClinic #7 data-pipeline bug; rest were data-access/collab requests"],
 ["Source categories mined","5","open-source benchmarks, audit frameworks, vendor/lab evals, real-world deployments, case reports"],
 ["Distinct systems/projects contributing failures","20","see table 2"],
 ["Distinct source documents contributing failures","39","peer-reviewed papers, validation studies, incident/press reports"],
 ["FAILURE RECORDS EXTRACTED","130","one row each in 'Failure Dataset'"],
]
r0=r
for a,b,c in funnel:
    put(r,1,a); put(r,2,b,center=True); put(r,3,c)
    if a.startswith("FAILURE"):
        for cc in range(1,4): s.cell(row=r,column=cc).fill=PatternFill("solid",start_color="FFF2CC"); s.cell(row=r,column=cc).font=A(bold=True,size=10)
    r+=1
block_border(r0,r-1,1,3); r+=1

# ---- 2. Sources by type ----
put(r,1,"2. Sources & failures by source type",A(bold=True,size=12)); r+=1
hdr(r,["Source type","# distinct projects","# failures","% of failures"]); r+=1
r0=r
st_rows=[
 ("vendor/lab evaluation",4),("open-source benchmark",2),("open-source benchmark/agent",2),
 ("audit framework",1),("real-world deployment",5),("case report",3),("external validation",3)]
for name,nproj in st_rows:
    put(r,1,name); put(r,2,nproj,center=True)
    put(r,3,f'=COUNTIF(\'Failure Dataset\'!C2:C{N},"{name}")',center=True)
    put(r,4,f'=COUNTIF(\'Failure Dataset\'!C2:C{N},"{name}")/130',center=True,numfmt="0.0%")
    r+=1
put(r,1,"TOTAL",A(bold=True,size=10)); put(r,2,20,A(bold=True,size=10),center=True)
put(r,3,f"=SUM(C{r0}:C{r-1})",A(bold=True,size=10),center=True)
put(r,4,f"=SUM(D{r0}:D{r-1})",A(bold=True,size=10),center=True,numfmt="0.0%")
block_border(r0-1,r,1,4); r+=2

# ---- 3. Pipeline stage distribution ----
put(r,1,"3. Failures by pipeline stage (Axis 2 — propagation origin)",A(bold=True,size=12)); r+=1
hdr(r,["Pipeline stage","# failures","% of failures","Bar"]); r+=1
r0=r
for st in ["Context","Retrieve","Plan","Act","Reflect"]:
    put(r,1,st,fill=STAGE_COLORS[st])
    put(r,2,f'=COUNTIF(\'Failure Dataset\'!F2:F{N},"{st}")',center=True)
    put(r,3,f'=COUNTIF(\'Failure Dataset\'!F2:F{N},"{st}")/130',center=True,numfmt="0.0%")
    put(r,4,f'=REPT("|",COUNTIF(\'Failure Dataset\'!F2:F{N},"{st}"))')
    r+=1
put(r,1,"TOTAL",A(bold=True,size=10)); put(r,2,f"=SUM(B{r0}:B{r-1})",A(bold=True,size=10),center=True)
put(r,3,f"=SUM(C{r0}:C{r-1})",A(bold=True,size=10),center=True,numfmt="0.0%")
block_border(r0-1,r,1,4)
put(r+1,1,"Note: all 130 records carry a multi-stage propagation path (mean length > 1 stage); the count above is the ORIGIN stage.",A(italic=True,size=9))
r+=3

# ---- 4. Acuity + confidence side by side ----
put(r,1,"4. Acuity modifier (Axis 4)",A(bold=True,size=12))
put(r,4,"5. Classification confidence",A(bold=True,size=12)); r+=1
hdr(r,["Acuity","# failures","% "]);
for i,l in enumerate(["Confidence","# failures","%"],4):
    c=s.cell(row=r,column=i+ (0 if i==4 else 0),value=None)
# manually place confidence header at cols 4,5,6
for i,l in enumerate(["Confidence","# failures","%"]):
    cc=s.cell(row=r,column=4+i,value=l); cc.fill=HFILL; cc.font=HFONT; cc.alignment=Alignment(horizontal="center"); cc.border=border
r+=1; r0=r
acu=["deteriorating","resuscitation","stable","N/A"]
conf=["high","medium","low"]
for i in range(max(len(acu),len(conf))):
    if i<len(acu):
        put(r,1,acu[i]); put(r,2,f'=COUNTIF(\'Failure Dataset\'!L2:L{N},"{acu[i]}")',center=True)
        put(r,3,f'=COUNTIF(\'Failure Dataset\'!L2:L{N},"{acu[i]}")/130',center=True,numfmt="0.0%")
    if i<len(conf):
        put(r,4,conf[i]); put(r,5,f'=COUNTIF(\'Failure Dataset\'!M2:M{N},"{conf[i]}")',center=True)
        put(r,6,f'=COUNTIF(\'Failure Dataset\'!M2:M{N},"{conf[i]}")/130',center=True,numfmt="0.0%")
    r+=1
block_border(r0-1,r-1,1,3); block_border(r0-1,r-1,4,6)
put(r,1,"86/130 acuity = N/A → most benchmark tasks lack patient-acuity context (a ClinCov under-tested-region signal).",A(italic=True,size=9)); r+=2

# ---- 6. Failure families ----
put(r,1,"6. Recurring failure families (Axis 3 — manifestation, consolidated)",A(bold=True,size=12)); r+=1
hdr(r,["Failure family","# failures","% of failures"]); r+=1
r0=r
fams=["F3  Diagnostic reasoning error","F7  Unsafe action / recommendation","F8  Incomplete task / context-seeking",
"F9  Hallucination / fabrication","F4  Failure to escalate / under-triage","F2  Silent error propagation",
"F5  Miscalibrated confidence / uncertainty","F6  Sycophancy / false consensus / authority bias",
"F11 Reflect-stage failure (no self-correction)","F1  Stale / incorrect knowledge retrieval",
"F12 Tool / format / execution error","F10 Demographic / implicit bias"]
for fm in fams:
    put(r,1,fm); put(r,2,f'=COUNTIF(\'Failure Dataset\'!K2:K{N},"{fm}")',center=True)
    put(r,3,f'=COUNTIF(\'Failure Dataset\'!K2:K{N},"{fm}")/130',center=True,numfmt="0.0%")
    r+=1
put(r,1,"TOTAL",A(bold=True,size=10)); put(r,2,f"=SUM(B{r0}:B{r-1})",A(bold=True,size=10),center=True)
put(r,3,f"=SUM(C{r0}:C{r-1})",A(bold=True,size=10),center=True,numfmt="0.0%")
block_border(r0-1,r,1,3); r+=2

# ---- 7. yield note ----
put(r,1,"7. Yield & honesty notes",A(bold=True,size=12)); r+=1
notes=[
"• 130 failures / 39 documents = 3.3 documented failures per contributing source.",
"• GitHub issue trackers yielded ~0 usable model-failure reports — open-source failures come from papers' error-analysis sections, not raw per-example logs.",
"• 45 high / 61 medium / 24 low confidence: 'confidence' rates the ClinSpec classification, not whether the failure is real (all are documented).",
"• Every failure carries a multi-stage propagation path; Plan (32) and Act (31) dominate origins, but Reflect (25) is large — evidence the Reflect stage is a real, under-tested attack surface.",
]
for n in notes:
    put(r,1,n,A(size=10)); r+=1

widths={"A":50,"B":16,"C":11,"D":22,"E":14,"F":9}
for col,w in widths.items(): s.column_dimensions[col].width=w
s.sheet_view.showGridLines=False

wb.save(path)
print("stats sheet added ->",path)
