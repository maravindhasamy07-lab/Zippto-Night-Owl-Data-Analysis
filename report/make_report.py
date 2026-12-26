import pathlib, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT = pathlib.Path(__file__).resolve().parents[1]
D="/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("S", D+"DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("B", D+"DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("S", normal="S", bold="B", italic="S", boldItalic="B")
b = ParagraphStyle("b", fontName="S", fontSize=10, leading=13.5, spaceAfter=5)
h1 = ParagraphStyle("h1", parent=b, fontName="B", fontSize=15, leading=19, spaceAfter=6)
h2 = ParagraphStyle("h2", parent=b, fontName="B", fontSize=11, spaceBefore=5, spaceAfter=3)
li = ParagraphStyle("li", parent=b, leftIndent=12, bulletIndent=2, spaceAfter=2)
code = ParagraphStyle("c", fontName="Courier", fontSize=7.3, leading=8.6, spaceAfter=6, leftIndent=6)
P = lambda t, s=b: Paragraph(t, s)
L = lambda items: [Paragraph(t, li, bulletText="•") for t in items]
def T(rows, w):
    t = Table([[P(str(c), ParagraphStyle("t", parent=b, fontSize=9, leading=11.5, spaceAfter=0, fontName="B" if i==0 else "S")) for c in r] for i,r in enumerate(rows)], colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.4,colors.HexColor("#cccccc")),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eef3fa")),("VALIGN",(0,0),(-1,-1),"TOP")]))
    return t
W = 499
s = [P("CFO memo: Zippto night delivery (00:00–04:00)", h1),
 P("<b>To:</b> CFO &nbsp;&nbsp; <b>Period:</b> 28 Sep – 22 Nov 2026 (8 weeks since launch)"),
 P("<b>Recommendation: do not keep night delivery in its current form.</b> End free night delivery now, cut Hyderabad and Gurugram from four night stores to two each, and give it four weeks to meet the test below. If it fails, or if Finance confirms refunds are a full loss and they cannot be reduced, stop night delivery."),
 P("Where we are", h2),
 *L(["Night loses <b>₹21.52 per order</b>; day makes ₹97.17. The night total is <b>−₹6.32 lakh in 8 weeks</b>, about −₹41 lakh a year at this run rate.",
     "Each night order earns ₹48.71 before store cost, against ₹70.23 of store cost. A store needs about 47 orders a night to break even at today's fee mix.",
     "Hyderabad (−₹52.14) and Gurugram (−₹50.65) average 21–24 orders per store-night. Mumbai (−₹9.41) and Bengaluru (−₹1.77) are close to break-even.",
     "Demand is real: 16.89% of orders, and 85.72% of night customers ordered twice or more. Day volume held steady after launch."]),
 P("Free delivery buys orders at a loss", h2),
 P("In the experiment, free delivery raised night orders per user by <b>14.85%</b> (0.650 to 0.747) but lowered night contribution per user by <b>₹12.48</b> (95% CI ₹10.80–14.16). Day orders showed no clear change."),
 P("Options (night contribution, 8 weeks)", h2),
 T([["Option","₹ lakh"],["Today: half of users get free delivery","−6.32"],["Free delivery for all","−8.92"],["₹25 fee for all","−3.68"],
    ["<b>₹25 fee + 2 night stores each in Hyderabad and Gurugram (90% of orders kept)</b>","<b>+0.88</b>"],["₹25 fee, Bengaluru and Mumbai only","+0.69"],["Stop night delivery","0.00"]],[400,99]),
 Spacer(1,5),
 P("The four-week test", h2),
 *L(["Every night store averages at least <b>37 orders a night</b> at the ₹25 fee.",
     "Hyderabad and Gurugram keep about <b>90%</b> of night orders after consolidation (below 88% their two stores miss 37), with night on-time not below the current 80%.",
     "Night refund rate falls from 2.72% towards the day rate of 1.81%."]),
 P("Main risk", h2),
 P("The figures above follow the brief and do not deduct refunds. If refunded GMV is lost in full, the recommended option becomes about <b>−₹2.5 lakh</b> (Bengaluru and Mumbai only: −₹1.7 lakh), so stopping would then be better. Finance should settle this first. Store consolidation is also an assumption: nothing in the data shows how far a rider can go and still deliver on time."),
 PageBreak(),
 P("Answers to the 12 questions", h1)]
s.append(T([["#","Question","Answer"],
 [1,"Delivered orders after cleaning","316,981"],
 [2,"Net GMV by city since launch","1. Bengaluru ₹3,21,23,771.74<br/>2. Mumbai ₹2,91,64,027.49<br/>3. Gurugram ₹1,70,17,372.66<br/>4. Hyderabad ₹1,68,15,852.52"],
 [3,"Night share of orders","16.89%"],[4,"Average order value","Night ₹475.08; day ₹575.30"],[5,"On-time %","Night 80.31%; day 66.58%"],
 [6,"Contribution margin per order","Night −₹21.52; day ₹97.17"],[7,"Most negative city (night)","Hyderabad, −₹52.14"],
 [8,"Night repeat rate","85.72% (7,687 of 8,968)"],[9,"Refund rate","Night 2.72%; day 1.81%"],
 [10,"Duplicate rows removed","3,702 (3,579 order rows + 123 refund rows)"],[11,"Raw rows stamped in UTC","102,224"],
 [12,"Night orders per assigned user","Free delivery 0.7467; control 0.6501; lift 14.85%"]],[25,190,284]))
s += [P("Cleaning and method", h2), *L([
 "Timestamps ending in Z (legacy_pos) were shifted +5:30 to IST. All night/day and launch cuts use IST.",
 "One row kept per order_id. Duplicate pairs from the two source systems matched on every business field after conversion.",
 "Test rows (is_test) removed; cancelled orders excluded. City taken from the store master, which resolves every spelling variant.",
 "Refunds are attached to the parent order, so a refund stamped hours later does not change its night/day class.",
 "Night store cost: ₹2,300 × 16 night-enabled stores × 56 nights = ₹20,60,800.",
 "Q1–Q12 were re-computed separately in pandas and matched."]),
 P("Limits", h2), *L([
 "Eight weeks of data; the annual figure is a straight-line run rate, not a forecast.",
 "Scenarios apply the experiment's fee response to all users and hold unit costs fixed.",
 "NIGHT15 orders average ₹60 discount. There is no control group for the code, so its effect on demand is unknown; test it with a holdout.",
 "There is no control group for the launch itself, so steady day volume suggests, but does not prove, that night orders are extra."]),
 PageBreak(), P("Appendix: queries", h1), P("Full cleaning SQL: sql/01_clean.sql in the repository.")]
for r in pd.read_csv(ROOT/"outputs/answers.csv").itertuples():
    s += [P(f"Q{r.q}. {r.question}", h2), Preformatted(r.query, code)]
SimpleDocTemplate(str(ROOT/"report/Zippto_Night_Owl_Report.pdf"), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=40, bottomMargin=40, title="Zippto Night Owl: CFO memo and analysis").build(s)
