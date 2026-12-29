"""Build the Week 01 slides. Dataset numbers are read from results/tables.

    python scripts/build_week01_slides.py
"""
from pathlib import Path

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

TABLES, FIGURES = Path("results/tables"), Path("results/figures")
OUT = Path("weekly_progress/week_01/week_01_progress.pptx")
INK, MUTED, BLUE, PALE = (RGBColor.from_string(c) for c in ("191919", "595959", "1757AC", "EAF2FC"))
WHITE = RGBColor(255, 255, 255)

n = pd.read_csv(TABLES / "audit_summary.csv").set_index("check").value
split = pd.read_csv(TABLES / "split_options.csv").set_index("split")
miss = pd.read_csv(TABLES / "week01_fig3_missing_values.csv").set_index("dataset")
var = pd.read_csv(TABLES / "week01_fig6_normal_variation_all.csv")
shared = pd.read_csv(TABLES / "overlapping_runs.csv").iloc[0]
cpu_n, lat_n = var.cpu_ratio.notna().sum(), var.latency_ratio.notna().sum()
cpu_hi, lat_hi = (var.cpu_ratio >= 1.5).sum(), (var.latency_ratio >= 1.5).sum()
long_split, short_split = split.loc["pilot 720 s"], split.loc["short 360 s"]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def write(frame, lines, size, color=INK, bold=False, gap=8):
    frame.word_wrap = True
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.space_after = Pt(gap)
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold, r.font.name, r.font.color.rgb = Pt(size), bold, "Calibri", color


def slide(title, notes):
    s = prs.slides.add_slide(prs.slide_layouts[5])
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(.6), Inches(.35), Inches(12.1), Inches(.8)
    t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    write(t.text_frame, [title], 30, bold=True, gap=0)
    t.text_frame.paragraphs[0].alignment = 1
    s.notes_slide.notes_text_frame.text = notes.strip()
    return s


def text(s, lines, x, y, w, h, size=20, **kw):
    write(s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame, lines, size, **kw)


def table(s, rows, x, y, widths, row_h, size=16):
    t = s.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows))).table
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            c = t.cell(i, j)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = BLUE if i == 0 else PALE if i % 2 else WHITE
            write(c.text_frame, [str(value)], size, WHITE if i == 0 else INK, bold=i == 0 or j == 0, gap=0)


def figure(s, name, alt, top=1.2, height=6.15, crop=.085, crop_bottom=0):
    """Place a figure without its own title strip, because the slide has a title."""
    path = FIGURES / name
    w, h = Image.open(path).size
    width = height * w / (h * (1 - crop - crop_bottom))
    pic = s.shapes.add_picture(str(path), Inches((13.333 - width) / 2), Inches(top), Inches(width), Inches(height))
    pic.crop_top, pic.crop_bottom = crop, crop_bottom
    pic._element.nvPicPr.cNvPr.set("descr", alt)


# 1
s = slide("Impact of Monitoring Baselines on Microservice Failure Detection", f"""
This is my first weekly progress meeting. This week I focused on dataset auditing and on planning the preprocessing.
I audited all {n['cases']} RCAEval cases. I checked the timestamps, the repeated runs, the monitoring features and the amount of normal data.
I found several data quality problems, such as missing values, different columns between repetitions, and two recordings that overlap.
Normal behaviour also varies between some repeated runs. This supports the reason for the study, but it is not a detection result.
No cleaning rule has been applied yet, and I have no detection results. Next I will finalise the cleaning rules.
Today I would like to discuss the training data size and the evaluation procedure with you.
""")
s.shapes.title.top, s.shapes.title.height = Inches(1.9), Inches(1.4)
text(s, ["Week 01 progress: dataset auditing and preprocessing planning", "30 December 2026"], .6, 3.4, 12, 1.2, 24, color=BLUE)
text(s, ["W.L.D.P.U.D.A. Goonatilake (2022/CSC/093)", "Supervisor: Dr. (Ms.) J. Samantha Tharani",
         "Computer Science, University of Jaffna"], .6, 5.1, 12, 1.5, 18, color=MUTED)

# 2
s = slide("Does the source of normal data change how well we detect failures?", """
A baseline is the normal data that a detector learns from. I compare three sources.
Same-run uses an earlier normal part of the run being tested. Other-run uses one other repetition. Pooled-run uses several other repetitions.
Same-run has already seen the history of the target run and the other two have not. I will always report that difference.
Each source is tested with three sets of signals, so there are nine conditions. The detector is Isolation Forest in all nine.
Isolation Forest separates points with random cuts. Unusual points are separated in fewer cuts.
RQ2 asks whether the effect changes with the fault type and the application.
This week's objectives were to verify the dataset, set up the code and find data problems.
""")
table(s, [["Signals", "Same-run", "Other-run", "Pooled-run"], ["Infrastructure", "A1", "A2", "A3"],
          ["Service response", "B1", "B2", "B3"], ["Combined", "C1", "C2", "C3"]], .6, 1.5, [3.6, 2.8, 2.8, 2.8], .62, 20)
text(s, ["One detector for all nine conditions: Isolation Forest, with the same settings and threshold procedure"], .6, 4.2, 12, .6, 18, color=MUTED)
text(s, ["This week: verify the dataset, set up tested code, and find data problems"], .6, 5.2, 12, .8, 22, bold=True)

# 3
s = slide("Dataset availability and structural checks completed", f"""
RCAEval is a public benchmark. Each case is one run of an application in which one fault was injected at a known time.
All {n['cases']} cases are present and readable. I also compared them with the index supplied with the dataset, and they match.
A scenario is one dataset suite, one application, one service and one fault. There are {n['scenarios']} scenarios, each with {n['fewest repetitions in a scenario']} to {n['most repetitions in a scenario']} repetitions.
Repetitions matter because other-run and pooled-run baselines need them.
Columns are grouped by the last part of the name. An older keyword search put some latency columns in the infrastructure group. The new rule is tested.
If asked about the two RE1 cases that were once reported as corrupted: both can be read in this version, and both have at least {n['fewest normal rows']} seconds of normal data.
Currency service loss 1 has no missing values. Product catalogue service CPU 3 is still mostly empty in its load and error columns, so it needs a rule.
""")
table(s, [["Work", "Result"],
          ["Dataset check", f"{n['cases']} of 735 cases readable, {n['cases with gaps in time']} with gaps in time"],
          ["Scenarios", f"{n['scenarios']}, each with {n['fewest repetitions in a scenario']} to {n['most repetitions in a scenario']} repetitions"],
          ["Feature groups", f"Every column assigned, {n['unassigned features']} left over"],
          ["Shared code", "One audit module with automated tests"],
          ["Figures", "Seven, each with its data table"]], .6, 1.5, [3.4, 8.7], .7, 20)
text(s, ["Not started: preprocessing, baselines and detection"], .6, 6.1, 12, .6, 20, color=MUTED)

# 4
s = slide(f"{long_split.cases} of {n['cases']} cases meet the duration requirement of a 720 s split", f"""
Each bar is one part of the dataset. RE1, RE2 and RE3 are its three suites. Darker blue means more normal data before the fault.
The {n['cases with under 720 normal rows']} cases with less than 720 seconds are all in RE1. Every case has at least {n['fewest normal rows']} seconds.
I must divide this normal data into training, calibration and test parts. Calibration data is used to set the alarm threshold.
{long_split.cases} cases meet the 720 second duration requirement, and only {long_split.cases_RE1} of them are from RE1. All {short_split.cases} cases meet the 360 second requirement, but then the model learns from only {short_split.train} seconds.
Meeting the duration requirement does not make a case suitable. Missing values, overlap and matching repetitions must be checked too.
This is my first question for you.
""")
figure(s, "week01_fig2_normal_data_length.png", "Stacked bars of cases by length of normal data for nine dataset parts. All cases under 720 seconds are in RE1.")

# 5
s = slide("Over a quarter of scenarios have normal medians at least 1.5× apart", f"""
Each dot is one scenario. I took the median normal value in each repetition and divided the highest by the lowest. One times means equal medians.
For CPU, {cpu_hi} of {cpu_n} scenarios ({100 * cpu_hi / cpu_n:.1f}%) differ by at least 1.5 times. For P90 latency, {lat_hi} of {lat_n} ({100 * lat_hi / lat_n:.1f}%) do.
P90 latency is the time within which 90 percent of requests finish.
Most scenarios are below 1.5 times, so I do not claim that the baseline always matters. It is a reason to test it.
The 1.5 mark is only a reading aid. Equal medians do not mean equal distributions.
{len(var) - lat_n} scenarios are missing on the latency side because those recordings have no P90 latency.
This is not a detection result. It does not show that the baseline changes detection. The experiments will test that.
""")
figure(s, "week01_fig6_normal_variation_all.png", "Dot plots of the ratio between highest and lowest normal medians per scenario, for CPU and P90 latency.")

# 6
s = slide("Some cases need a rule before they are used as baselines", f"""
I have not removed anything. These are the problems that need a rule next week.
The most important one for RQ1 is the overlap. Sock Shop orders disk repetition 2 starts {shared.later_start_after_earlier_injection_s} seconds after the fault in repetition 1, and they share {shared.shared_seconds} seconds of the same data. So part of its normal period may show recovery.
Repetitions often have different columns, so I must use the columns that they share.
The heat map shows missing values. Darker blue means more are missing.
In RE3 Train Ticket, about a third of latency values are missing, so response-only results may be weaker there because of the recording.
{n['cases with columns of another application']} cases contain columns from a different application. The foreign columns are mostly empty.
The grey cells show that RE1 has no disk or socket metrics, so RE1 and RE2 disk results are not directly comparable.
{n['cases starting within 60 s after the previous run ended']} runs start within one minute of the previous run. I will test whether their early normal data is affected.
""")
text(s, ["Missing values (%) by dataset part and metric type, before any imputation"], .6, 1.1, 12.1, .4, 16, color=MUTED)
figure(s, "week01_fig3_missing_values.png", "Heat map of the percentage of missing values by dataset part and metric type. RE3 Train Ticket is highest: "
       f"{miss.loc['RE3-TT', 'Latency']:.0f}% of latency and {miss.loc['RE3-TT', 'Errors']:.0f}% of error values.", top=1.55, height=4.3, crop=.155, crop_bottom=.085)
text(s, [f"Two repetitions share {shared.shared_seconds} s of data",
         f"Columns differ between repetitions in {n['scenarios whose repetitions have different columns']} of {n['scenarios']} scenarios"], .6, 6.1, 6.2, 1, 17)
text(s, [f"{n['cases with no error columns']} RE2 cases have no error columns",
         f"{n['cases with columns of another application']} cases contain another application's columns"], 7.0, 6.1, 5.8, 1, 17)

# 7
s = slide("Proposed data cleaning and preprocessing", f"""
These are proposed actions. None of them has been applied yet, and the raw files will never be changed.
Missing values: I split in time order first, then learn any filling rule from the training part only. I will not fill backwards in time.
Columns: I will keep the features that the compared repetitions share, in the same order.
Overlap: repetitions 1 and 2 of Sock Shop orders disk are not independent, so one must not simply be the baseline for the other.
Missing error columns: we do not know why they are absent. I will not replace them with zero without a reason.
Another application's columns: I will check them and leave them out of the analysis.
Normal period length: the window must be the same for the cases being compared. The length is my first question on the next slide.
Possible recovery: {n['cases starting within 60 s after the previous run ended']} runs start within one minute of the previous run. I will test their early normal data before I write any exclusion rule.
""")
table(s, [["Problem found", "Proposed action"],
          ["Missing values", "Set filling rules using training data only"],
          ["Different columns", "Use the features shared by the compared repetitions"],
          ["Overlapping recordings", "Keep shared data out of separate training and test sets"],
          ["No error columns", "Check why they are absent before choosing features"],
          ["Another application's columns", "Verify, then leave out of the analysis"],
          ["Different normal lengths", "Use one standard window, once agreed"],
          ["Possible recovery in normal data", "Test the affected runs, then define a rule"]], .6, 1.3, [4.6, 7.5], .58, 18)
text(s, ["Proposed only: nothing has been applied yet"], .6, 6.05, 12, .5, 20, bold=True)
text(s, ["Expected output: a cleaned and validated dataset, ready for building baselines"], .6, 6.55, 12, .5, 18, color=MUTED)

# 8
s = slide("Proposed next steps and supervisor discussion", f"""
Next week I will write the cleaning and eligibility rules and show which cases remain.
Question 1. The 720 second split leaves out most of RE1. The 360 second split keeps all cases but has less training data. I suggest 360 seconds for the main study and 720 seconds as a check, but this is your decision.
Question 2. If one alarm is enough, almost any detector looks good. I would apply the same rule to normal periods and report false-alert events too.
Question 3. The shortest run has {n['fewest rows after injection']} seconds after injection. A longer window would not be complete for every case, so I suggest no more than that.
Question 4. The proposal says that no new deployment is needed, so I would treat the simulator as optional unless you require it.
Question 5. The proposal has a 12-month plan. I am aiming for 30 April 2027.
""")
text(s, ["Next week: eligibility rules, common features and missing-value rules"], .6, 1.3, 12, .6, 20, color=BLUE, bold=True)
table(s, [["Question", "Options", "My suggestion"],
          ["1. Split", f"720 s ({long_split.cases} cases) or 360 s (all {short_split.cases}, less training data)?", "360 s for the main study, 720 s as a check"],
          ["2. Detection rule", "One alarm, several in a row, or several in a window?", "More than one alarm, and the same rule on normal data"],
          ["3. Evaluation window", "How long after injection?", f"At most {n['fewest rows after injection']} s, the shortest run"],
          ["4. Simulator", "Required, or supporting work?", "Optional"],
          ["5. Timeline", "Is finishing before the proposal's 12 months acceptable?", "Finish by 30 April 2027"]], .6, 2.1, [2.7, 4.9, 4.5], .8, 18)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
