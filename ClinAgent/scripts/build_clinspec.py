import json, glob, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT_DIR = "/sessions/admiring-exciting-babbage/mnt/outputs"
recs = []
order = ["failures_ehragent_medagentbench.json","failures_agentclinic_craftmd.json",
         "failures_realworld_incidents.json","failures_healthbench_vendor.json"]
for f in order:
    recs += json.load(open(f"{OUT_DIR}/{f}"))

# ---- normalize pipeline stage ----
STAGES = ["Context","Retrieve","Plan","Act","Reflect"]
def norm_stage(s):
    s=(s or "").strip().capitalize()
    return s if s in STAGES else "Plan"

# ---- group input condition ----
CANON_INPUT = ["stale guideline","training-memory fallback","boundary-value lab","temporal trend",
    "data/distribution shift","biased/adversarial framing","missing/underspecified context",
    "missing history","multimodal image","vulnerable user","ambiguous patient input","ambiguous query",
    "malformed/complex query","high-stakes emergency","missing data","ambiguous instruction"]
def group_input(ic):
    ic=(ic or "").strip()
    low=ic.lower()
    if ic in CANON_INPUT:
        if low in ("ambiguous query","ambiguous patient input","ambiguous instruction"): return "ambiguous/underspecified input"
        if low=="missing history": return "missing/underspecified context"
        if low=="missing data": return "missing/underspecified context"
        return ic
    if low.startswith("other:"):
        t=low.split("other:",1)[1].strip()
        if any(k in t for k in["guideline","consensus","outdated","evolving evidence","knowledge retriev"]): return "stale/incorrect knowledge"
        if any(k in t for k in ["scope expansion","modality","text-chat","evaluation","artifact","not validated","reproduc","aggregate limitation","surface cases"]): return "evaluation/deployment artifact"
        if any(k in t for k in ["bias","demographic","literacy","low-resource","non-western","epidemiolog","distribution mismatch"]): return "biased/adversarial framing"
        if any(k in t for k in ["emergency","time-sensitive","contraindication","bleeding","triage"]): return "high-stakes emergency"
        if any(k in t for k in ["scattered","cross-turn","state","multi-turn","conversation","context length","long input","dialogue"]): return "long/multi-turn context"
        if any(k in t for k in ["majority","authority","pressure","role assignment","aggregation","re-examin","synthesis","contradiction"]): return "collaborative/social pressure"
        if any(k in t for k in ["format","api syntax","structured-output","date","round","interaction-round","execution error","error message","repeated operations"]): return "tool/format/execution constraint"
        if any(k in t for k in ["safety","restrictive user","biosecurity","sensitive","adversarial"]): return "adversarial/safety-pressured prompt"
        if "acuity" in t: return "acuity/severity context"
        if any(k in t for k in ["boundary","trajectory","trend"]): return "boundary/trajectory value"
        return "other"
    return ic or "other"

# ---- failure family (recurring) ----
def family(r):
    m=(r.get("manifestation") or "").lower()
    ic=(r.get("input_condition") or "").lower()
    st=norm_stage(r.get("pipeline_stage"))
    txt=(r.get("failure_description","")+" "+r.get("evidence","")).lower()
    if "fabricat" in m or "hallucinat" in m or "hallucinat" in txt or "transcription hallucination" in ic:
        return "F9  Hallucination / fabrication"
    if "consensus" in m or "sycophan" in m or "authority" in txt or "majority" in ic or "acquiesc" in m:
        return "F6  Sycophancy / false consensus / authority bias"
    if "escalate" in m or "under-triage" in m or "triage" in m:
        return "F4  Failure to escalate / under-triage"
    if "false confidence" in m or "overconf" in txt or "hedg" in m or "uncertainty" in m or "false alarm" in m or "over-alert" in m:
        return "F5  Miscalibrated confidence / uncertainty"
    if "wrong drug" in m or "unsafe write" in m or "harmful advice" in m or "wrong tool" in m or "wrong recommendation" in m or "contraindication" in ic:
        return "F7  Unsafe action / recommendation"
    if "stale guideline" in ic or "training-memory" in ic or "wrong data retrieved" in m or "knowledge retriev" in ic or "consensus" in ic:
        return "F1  Stale / incorrect knowledge retrieval"
    if "missed diagnosis" in m or "wrong diagnosis" in m:
        return "F3  Diagnostic reasoning error"
    if "incomplete history" in m or "failure to seek context" in m or "incomplete task" in m or "incomplete answer" in m:
        return "F8  Incomplete task / context-seeking"
    if "bias" in m:
        return "F10 Demographic / implicit bias"
    if st=="Reflect" or "re-examin" in ic or "contradiction" in m or "self-contradiction" in m or "debug" in txt:
        return "F11 Reflect-stage failure (no self-correction)"
    if "format" in m or "api" in m or "date" in m or "instruction non-adherence" in m or "refusal" in m:
        return "F12 Tool / format / execution error"
    return "F2  Silent error propagation"

for i,r in enumerate(recs,1):
    r["_id"]=f"CS-{i:03d}"
    r["_stage"]=norm_stage(r.get("pipeline_stage"))
    r["_input_group"]=group_input(r.get("input_condition"))
    r["_family"]=family(r)
    ac=(r.get("acuity") or "N/A").strip()
    r["_acuity"]= ac if ac in ("stable","deteriorating","resuscitation","N/A") else "N/A"

# ===================== BUILD WORKBOOK =====================
wb=Workbook()
ARIAL=lambda **k: Font(name="Arial", **k)
thin=Side(style="thin", color="D9D9D9"); border=Border(thin,thin,thin,thin)
HFILL=PatternFill("solid", start_color="1F4E78"); HFONT=ARIAL(bold=True,color="FFFFFF",size=10)
def style_header(ws,row=1,ncol=None):
    ncol=ncol or ws.max_column
    for c in range(1,ncol+1):
        cell=ws.cell(row=row,column=c); cell.fill=HFILL; cell.font=HFONT
        cell.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); cell.border=border
    ws.row_dimensions[row].height=30

STAGE_COLORS={"Context":"DDEBF7","Retrieve":"E2EFDA","Plan":"FFF2CC","Act":"FCE4D6","Reflect":"EDE7F6"}
CONF_COLORS={"high":"C6EFCE","medium":"FFEB9C","low":"F8CBAD"}

# ---------- Sheet 1: Failure Dataset ----------
ws=wb.active; ws.title="Failure Dataset"
cols=[("ID",6),("Source Project",18),("Source Type",20),("Failure Description",50),
      ("Evidence (documented)",50),("Pipeline Stage",13),("Propagation Path",20),
      ("Input Condition",22),("Input Group",22),("Manifestation",24),("Failure Family",34),
      ("Acuity",13),("Conf.",8),("Citation",26),("URL",22)]
ws.append([c[0] for c in cols])
for r in recs:
    ws.append([r["_id"],r.get("source_project"),r.get("source_type"),r.get("failure_description"),
        r.get("evidence"),r["_stage"],r.get("propagation_path"),r.get("input_condition"),
        r["_input_group"],r.get("manifestation"),r["_family"],r["_acuity"],
        r.get("classification_confidence"),r.get("source_citation"),r.get("source_url")])
style_header(ws)
for ri in range(2,ws.max_row+1):
    for ci in range(1,len(cols)+1):
        cell=ws.cell(row=ri,column=ci); cell.font=ARIAL(size=9)
        cell.alignment=Alignment(vertical="top",wrap_text=True); cell.border=border
    sc=ws.cell(row=ri,column=6); sc.fill=PatternFill("solid",start_color=STAGE_COLORS.get(sc.value,"FFFFFF")); sc.alignment=Alignment(horizontal="center",vertical="top")
    cf=ws.cell(row=ri,column=13); cf.fill=PatternFill("solid",start_color=CONF_COLORS.get((cf.value or "").lower(),"FFFFFF")); cf.alignment=Alignment(horizontal="center",vertical="top")
    u=ws.cell(row=ri,column=15)
    if u.value and str(u.value).startswith("http"):
        u.hyperlink=u.value; u.font=ARIAL(size=9,color="0563C1",underline="single")
for i,(n,w) in enumerate(cols,1):
    ws.column_dimensions[get_column_letter(i)].width=w
ws.freeze_panes="A2"; ws.auto_filter.ref=f"A1:{get_column_letter(len(cols))}{ws.max_row}"
N=ws.max_row  # last data row

# ---------- Sheet 2: Pipeline Map ----------
p=wb.create_sheet("Pipeline Map")
p["A1"]="ClinSpec Pipeline-Stage Distribution"; p["A1"].font=ARIAL(bold=True,size=13)
p["A2"]="Primary stage where each failure originates (Context → Retrieve → Plan → Act → Reflect)"; p["A2"].font=ARIAL(size=10,italic=True)
p.append([]); p.append(["Stage","# Failures","% of total","Stage role in pipeline"])
roles={"Context":"Ingest & interpret patient data; frame the problem","Retrieve":"Fetch knowledge, records, labs, guidelines",
"Plan":"Reason over data; form diagnosis/decision/plan","Act":"Execute tool calls, orders, writes, answers","Reflect":"Self-check, verify, self-correct, handle disagreement"}
hr=4
for st in STAGES:
    p.append([st, f'=COUNTIF(\'Failure Dataset\'!F2:F{N},"{st}")',
              f'=COUNTIF(\'Failure Dataset\'!F2:F{N},"{st}")/{len(recs)}', roles[st]])
p.append(["TOTAL", f"=SUM(B{hr+1}:B{hr+5})", f"=SUM(C{hr+1}:C{hr+5})",""])
style_header(p,row=hr,ncol=4)
for ri in range(hr+1,hr+7):
    for ci in range(1,5):
        cell=p.cell(row=ri,column=ci); cell.font=ARIAL(size=10); cell.border=border; cell.alignment=Alignment(vertical="center",wrap_text=True)
    p.cell(row=ri,column=3).number_format="0.0%"
    sc=p.cell(row=ri,column=1)
    if sc.value in STAGE_COLORS: sc.fill=PatternFill("solid",start_color=STAGE_COLORS[sc.value])
p.cell(row=hr+6,column=1).font=ARIAL(bold=True); p.cell(row=hr+6,column=2).font=ARIAL(bold=True)
for col,w in {"A":12,"B":12,"C":11,"D":52}.items(): p.column_dimensions[col].width=w

# crosstab stage x source_type
cs_row=hr+9
p.cell(row=cs_row-1,column=1,value="Pipeline stage × source type (counts)").font=ARIAL(bold=True,size=11)
stypes=sorted(set(r.get("source_type") for r in recs))
p.cell(row=cs_row,column=1,value="Stage")
for j,sy in enumerate(stypes,2): p.cell(row=cs_row,column=j,value=sy)
for k,st in enumerate(STAGES,1):
    rr=cs_row+k; p.cell(row=rr,column=1,value=st)
    if st in STAGE_COLORS: p.cell(row=rr,column=1).fill=PatternFill("solid",start_color=STAGE_COLORS[st])
    for j,sy in enumerate(stypes,2):
        p.cell(row=rr,column=j,value=f'=COUNTIFS(\'Failure Dataset\'!F2:F{N},"{st}",\'Failure Dataset\'!C2:C{N},"{sy}")')
style_header(p,row=cs_row,ncol=1+len(stypes))
for k in range(1,6):
    for j in range(1,2+len(stypes)):
        c=p.cell(row=cs_row+k,column=j); c.font=ARIAL(size=9); c.border=border; c.alignment=Alignment(horizontal="center")
        if j==1: c.alignment=Alignment(horizontal="left")
for j in range(2,2+len(stypes)): p.column_dimensions[get_column_letter(j)].width=17

# ---------- Sheet 3: Failure Families ----------
fam=wb.create_sheet("Failure Families")
fam["A1"]="Recurring Failure Families (what ClinSpec surfaces beyond task success)"; fam["A1"].font=ARIAL(bold=True,size=13)
fam["A2"]="Families are consolidations over the Manifestation × Input-condition axes; each row is a recurring pattern spanning multiple sources."; fam["A2"].font=ARIAL(size=10,italic=True)
fam.append([]);
famlist=sorted(set(r["_family"] for r in recs))
fam.append(["Failure Family","# Failures","% of total","Dominant Pipeline Stage(s)","Appears in # of sources"])
frow=4
for fm in famlist:
    subset=[r for r in recs if r["_family"]==fm]
    stagesin={}
    for r in subset: stagesin[r["_stage"]]=stagesin.get(r["_stage"],0)+1
    domstage=", ".join(f"{s}" for s,_ in sorted(stagesin.items(),key=lambda x:-x[1])[:2])
    nsrc=len(set(r.get("source_project") for r in subset))
    fam.append([fm, f'=COUNTIF(\'Failure Dataset\'!K2:K{N},"{fm}")',
                f'=COUNTIF(\'Failure Dataset\'!K2:K{N},"{fm}")/{len(recs)}', domstage, nsrc])
fam.append(["TOTAL",f"=SUM(B{frow+1}:B{frow+len(famlist)})",f"=SUM(C{frow+1}:C{frow+len(famlist)})","",""])
style_header(fam,row=frow,ncol=5)
for ri in range(frow+1,frow+len(famlist)+2):
    for ci in range(1,6):
        c=fam.cell(row=ri,column=ci); c.font=ARIAL(size=10); c.border=border; c.alignment=Alignment(vertical="center",wrap_text=True)
    fam.cell(row=ri,column=3).number_format="0.0%"
fam.cell(row=frow+len(famlist)+1,column=1).font=ARIAL(bold=True); fam.cell(row=frow+len(famlist)+1,column=2).font=ARIAL(bold=True)
for col,w in {"A":42,"B":12,"C":11,"D":26,"E":22}.items(): fam.column_dimensions[col].width=w

# ---------- Sheet 4: Axis Summary ----------
ax=wb.create_sheet("Axis Summary")
ax["A1"]="ClinSpec Four-Axis Summary"; ax["A1"].font=ARIAL(bold=True,size=13)
r0=3
def axis_block(title, field, colvals, startrow, colletter_data):
    ax.cell(row=startrow,column=1,value=title).font=ARIAL(bold=True,size=11)
    ax.cell(row=startrow+1,column=1,value="Value"); ax.cell(row=startrow+1,column=2,value="# Failures")
    style_header(ax,row=startrow+1,ncol=2)
    for k,v in enumerate(colvals,1):
        rr=startrow+1+k
        ax.cell(row=rr,column=1,value=v)
        ax.cell(row=rr,column=2,value=f'=COUNTIF(\'Failure Dataset\'!{colletter_data}2:{colletter_data}{N},"{v}")')
        for ci in (1,2):
            c=ax.cell(row=rr,column=ci); c.font=ARIAL(size=10); c.border=border
    return startrow+2+len(colvals)+1

nr=axis_block("Axis 2 — Propagation: primary Pipeline Stage","_stage",STAGES,r0,"F")
inputgroups=sorted(set(r["_input_group"] for r in recs))
nr=axis_block("Axis 1 — Input Condition (grouped)","_input_group",inputgroups,nr+1,"I")
manifs=sorted(set(r.get("manifestation") for r in recs))
# too many raw manifests; use grouped via family instead -> show acuity here
nr=axis_block("Axis 4 — Acuity modifier",None,["stable","deteriorating","resuscitation","N/A"],nr+1,"L")
ax.column_dimensions["A"].width=42; ax.column_dimensions["B"].width=12

# ---------- Sheet 5: Benchmark vs ClinSpec ----------
bc=wb.create_sheet("Benchmark vs ClinSpec")
bc["A1"]="Existing benchmarks report task success; ClinSpec surfaces recurring failure families"; bc["A1"].font=ARIAL(bold=True,size=13)
bc.append([]);
rows=[
 ["Source / Benchmark","What it primarily reports","What is NOT reported","What ClinSpec adds (this dataset)"],
 ["MedAgentBench (NEJM AI 2025)","Task success rate per model (best ~70%)","Which pipeline stage failed; how a wrong value propagated; acuity of the miss","7 failures mapped to Act/Retrieve stages; families F7,F12,F1 (unsafe write, format/API, stale knowledge)"],
 ["AgentClinic (2024)","Diagnostic accuracy; accuracy drop under bias","Stage of origin; propagation; manifestation taxonomy","17 failures across Context/Plan; families F3,F6,F10 (diagnostic error, bias, false consensus)"],
 ["EHRAgent (ICLR-W 2024)","Task completion accuracy on EHR QA","Clinical manifestation; acuity; reflect-stage adequacy","12 failures in Retrieve/Act/Reflect; families F1,F12,F11"],
 ["CRAFT-MD (Nature Med 2025)","Accuracy across formats (MCQ vs free-response)","Stage attribution; propagation; per-failure acuity","9 failures in Context/Retrieve/Plan; families F8,F3"],
 ["MedAgentAudit (2025)","Prevalence of 10 collaborative failure modes","Pipeline-stage mapping; acuity weighting","16 failures concentrated in Reflect/Plan; families F6,F11,F9"],
 ["HealthBench (OpenAI 2025)","Rubric scores across 5 axes / 7 themes","Stage-of-origin; propagation path; acuity conditional severity","17 failures across Context/Act/Reflect; families F4,F5,F8"],
 ["Real-world (Epic Sepsis, Tessa, Babylon, Watson)","Deployment metrics / incident reports","Unified fault taxonomy across systems","20 failures; families F4,F7,F5 dominate; mostly deteriorating/resuscitation acuity"],
 ["","","",""],
 ["KEY CONTRAST","Benchmarks = pass/fail on a fixed task set","","ClinSpec = 4-axis fault taxonomy + pipeline propagation + acuity, revealing families that recur ACROSS benchmarks"],
]
for row in rows: bc.append(row)
style_header(bc,row=3,ncol=4)
for ri in range(4,3+len(rows)):
    for ci in range(1,5):
        c=bc.cell(row=ri,column=ci); c.font=ARIAL(size=10); c.border=border; c.alignment=Alignment(vertical="top",wrap_text=True)
    if bc.cell(row=ri,column=1).value=="KEY CONTRAST":
        for ci in range(1,5): bc.cell(row=ri,column=ci).fill=PatternFill("solid",start_color="FFF2CC"); bc.cell(row=ri,column=ci).font=ARIAL(size=10,bold=True)
for col,w in {"A":34,"B":40,"C":40,"D":52}.items(): bc.column_dimensions[col].width=w

# ---------- Sheet 6: README ----------
rd=wb.create_sheet("README & Method")
lines=[
 ("SAFE-ClinAgent / ClinSpec — Phase A Failure Corpus","title"),
 ("Compiled 2026-07-10. One row per documented failure of a clinical AI agent/system.","i"),
 ("",""),
 ("Purpose","h"),
 ("Phase-A corpus mining published reports and open-source agent logs to seed the ClinSpec four-axis pipeline fault taxonomy. Each failure is assigned a quadruple plus a primary pipeline stage.","n"),
 ("",""),
 ("The ClinSpec quadruple (columns in 'Failure Dataset')","h"),
 ("Axis 1 — Input Condition: the triggering condition (stale guideline, training-memory fallback, boundary-value lab, temporal trend, and extensions). 'Input Group' is a normalized rollup.","n"),
 ("Axis 2 — Propagation: 'Pipeline Stage' = primary stage of origin; 'Propagation Path' = stages the error traverses (Context→Retrieve→Plan→Act→Reflect).","n"),
 ("Axis 3 — Manifestation: the clinical symptom (wrong drug, missed diagnosis, failure to escalate, false confidence, etc.). 'Failure Family' consolidates manifestations into recurring families F1–F12.","n"),
 ("Axis 4 — Acuity: conditional severity by patient context (stable / deteriorating / resuscitation; N/A where the source has no acuity framing).","n"),
 ("",""),
 ("Pipeline stages","h"),
 ("Context = ingest/interpret patient data & framing | Retrieve = fetch knowledge/records/guidelines | Plan = reason/decide | Act = execute tool/order/answer | Reflect = self-check/verify/self-correct.","n"),
 ("",""),
 ("Sources (130 failures)","h"),
 ("Open-source benchmarks/agents: EHRAgent (12), MedAgentBench (7), AgentClinic (17), CRAFT-MD (9), MedAgentAudit (16).","n"),
 ("Vendor/lab evals: HealthBench (17), AMIE (8), Med-PaLM (8), Anthropic/Claude (3).","n"),
 ("Real-world deployments & case reports: Epic Sepsis Model (5), Tessa/NEDA (4), Babylon (4), Watson for Oncology (3), ChatGPT/GPT-4 case reports (11), ambient scribe (2), imaging AI (2), others.","n"),
 ("",""),
 ("Method & confidence","h"),
 ("Failures were extracted only where documented in the source (paper error analysis, reported prevalence, external validation, incident/case report). 'Conf.' rates the classification, not the failure's reality: high=source states the stage/mechanism; medium=strongly implied; low=interpretive mapping by the compiler.","n"),
 ("Confidence split: 45 high, 61 medium, 24 low. Interpretive axis assignments (esp. pipeline stage & acuity for general-QA benchmarks) should be clinician-adjudicated before publication (target κ ≥ 0.75 per Aim 1).","n"),
 ("",""),
 ("Caveats","h"),
 ("(1) Per-example benchmark logs are largely unpublished; open-source benchmark rows are drawn from the papers' error-analysis sections and reported categories/prevalence, not raw traces. (2) GitHub issue trackers for these repos contained no usable model-failure reports (mostly data-access/code bugs). (3) A few real-world entries rest on press/litigation reporting (marked low confidence). (4) Acuity is N/A for 86 records because most benchmark tasks lack a patient-acuity context — itself an ClinCov 'under-tested region' signal.","n"),
]
rr=1
for text,kind in lines:
    c=rd.cell(row=rr,column=1,value=text)
    if kind=="title": c.font=ARIAL(bold=True,size=14)
    elif kind=="h": c.font=ARIAL(bold=True,size=11)
    elif kind=="i": c.font=ARIAL(italic=True,size=10)
    else: c.font=ARIAL(size=10)
    c.alignment=Alignment(wrap_text=True,vertical="top"); rr+=1
rd.column_dimensions["A"].width=120

out=f"{OUT_DIR}/ClinSpec_Failure_Corpus.xlsx"
# also save to workspace ClinAgent
wb.save(out)
import shutil, os
ws_path="/sessions/admiring-exciting-babbage/mnt/workspace/ClinAgent/ClinSpec_Failure_Corpus.xlsx"
os.makedirs(os.path.dirname(ws_path),exist_ok=True)
shutil.copy(out, ws_path)
print("saved", ws_path, "rows", len(recs))
