from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "tmp" / "w5a2-evidence"
OUT = ROOT / "output" / "docx" / "EGN475_W5A2_PoudelSwastika.docx"

REPO = "https://github.com/swastikapoudel-boop/EGN475-Bella-Vista-Salon"
RELEASE = f"{REPO}/releases/tag/v0.2"
COMMITS = {
    1: f"{REPO}/commit/b425066",
    2: f"{REPO}/commit/ffc6a9a",
    8: f"{REPO}/commit/aa3e06c",
}


def set_cell_fill(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=80, bottom=80, end=80):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    relationship_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.extend([color, underline])
    run.append(props)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.add_run("Poudel  ")
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, end])


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.style = doc.styles[f"Heading {level}"]
    p.add_run(text)
    return p


def add_labeled_link(doc, label, text, url):
    p = doc.add_paragraph()
    p.add_run(f"{label}: ").bold = True
    add_hyperlink(p, text, url)
    return p


def style_table(table, header=True, font_size=8):
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1
                for run in paragraph.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size)
            if header and row_index == 0:
                set_cell_fill(cell, "446B48")
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)


def add_evidence_page(doc, title, feedback, before_name, after_name, summary):
    doc.add_page_break()
    add_heading(doc, title)
    p = doc.add_paragraph()
    p.add_run(f"Feedback item: {feedback}\n").bold = True
    p.add_run(summary)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EVIDENCE / before_name), width=Inches(5.7))
    caption = doc.add_paragraph("Before")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EVIDENCE / after_name), width=Inches(5.7))
    caption = doc.add_paragraph("After")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)
section.different_first_page_header_footer = True
add_page_number(section.header.paragraphs[0])

styles = doc.styles
styles["Normal"].font.name = "Times New Roman"
styles["Normal"].font.size = Pt(11)
styles["Normal"].paragraph_format.space_after = Pt(6)
for name in ("Heading 1", "Heading 2"):
    styles[name].font.name = "Times New Roman"
    styles[name].font.color.rgb = RGBColor(0, 0, 0)

# Cover page
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Iteration Log: Changes from Feedback")
r.bold = True
r.font.size = Pt(20)
p = doc.add_paragraph("EGN 475 – Week 5 – Assignment 5.2")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].font.size = Pt(14)
for line in ("Swastika Poudel", "Atlantis University", "December 17, 2026", "Selected business: Bella Vista Salon"):
    p = doc.add_paragraph(line)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_labeled_link(doc, "GitHub repository", REPO, REPO).alignment = WD_ALIGN_PARAGRAPH.CENTER
add_labeled_link(doc, "Release v0.2", RELEASE, RELEASE).alignment = WD_ALIGN_PARAGRAPH.CENTER

# Iteration log
doc.add_page_break()
add_heading(doc, "Iteration Log")
doc.add_paragraph(
    "The following items come from the two Week 4 usability-test tables. "
    "Each observation is separated into one decision so the reason and resulting work are traceable."
)
headers = ["#", "Feedback (who and what)", "Decision", "Reason", "Change made", "Commit link"]
rows = [
    ["1", "Tester 1: Booking took 1 minute 20 seconds and felt a little slow.", "Do now", "High-impact main flow; clear guidance is a small change.", "Added a three-step guide, hours, confirmation explanation, and prices in the service selector.", "Commit b425066"],
    ["2", "Tester 1: The Blowout price took 60 seconds to find.", "Do now", "Price is a key decision and should be visible at a glance.", "Added prominent price badges beside duration on every service card.", "Commit ffc6a9a"],
    ["3", "Tester 1: Hair Coloring information and duration were found quickly.", "Will not do", "The task was completed in 35 seconds with no reported problem.", "None", "None"],
    ["4", "Tester 1: Appointment information was completed quickly.", "Will not do", "The 40-second result did not show a usability problem.", "None", "None"],
    ["5", "Tester 2: Exploring the services page was very quick.", "Will not do", "Positive feedback confirms the current navigation works.", "None", "None"],
    ["6", "Tester 2: Adding a service was completed in under one minute.", "Do later", "The staff form works; further polish has lower impact than customer booking.", "None this iteration", "None"],
    ["7", "Tester 2: Reviewing appointment information took about one minute.", "Do later", "The task succeeded and needs more evidence before redesigning it.", "Monitor in the next test", "None"],
    ["8", "Tester 2: The staff calendar was confusing and took about two minutes.", "Do now", "This was the slowest task and the tester named it as confusing.", "Added status totals, color badges, instructions, and clearer action labels.", "Commit aa3e06c"],
]
table = doc.add_table(rows=1, cols=len(headers))
for cell, text in zip(table.rows[0].cells, headers):
    cell.text = text
for values in rows:
    cells = table.add_row().cells
    for cell, text in zip(cells, values):
        cell.text = text
    number = int(values[0])
    if number in COMMITS:
        cells[-1].text = ""
        add_hyperlink(cells[-1].paragraphs[0], values[-1], COMMITS[number])
style_table(table, font_size=7.5)

# Evidence pages
add_evidence_page(
    doc,
    "Change 1: Clearer Booking Flow",
    "#1 – booking felt slow and took 1 minute 20 seconds",
    "booking-before.png",
    "booking-after.png",
    "The updated form shows the three stages, explains business hours and confirmation, and includes price information in the service choice.",
)
add_evidence_page(
    doc,
    "Change 2: Easier Price Scanning",
    "#2 – the Blowout price took 60 seconds to find",
    "services-before.png",
    "services-after.png",
    "Prices now appear in high-contrast rounded badges, separated from duration, so customers can compare cards without reading a full sentence.",
)
add_evidence_page(
    doc,
    "Change 3: Simpler Staff Calendar",
    "#8 – the calendar was confusing and took about two minutes",
    "calendar-before.png",
    "calendar-after.png",
    "The staff view now summarizes status counts, explains which records require action, uses colored status badges, and gives buttons explicit action labels.",
)

# Release notes and reflection
doc.add_page_break()
add_heading(doc, "Release v0.2")
add_labeled_link(doc, "Release link", RELEASE, RELEASE)
doc.add_paragraph("Release notes:")
for item in (
    "Feedback #1: Added a three-step appointment guide, business-hours reminder, confirmation explanation, and price information in the service selector.",
    "Feedback #2: Added prominent price badges to make service costs easier to scan.",
    "Feedback #8: Added appointment-status totals, colored badges, staff instructions, and clearer action labels.",
    "Verification: Repeated the services, booking, and appointment-management flows after the changes; all three pages returned successfully.",
):
    doc.add_paragraph(item, style="List Bullet")

add_heading(doc, "Reflection")
reflection = (
    "What surprised me most was that both testers could finish every task, but completion alone did not mean the experience was clear. "
    "Tester 1 needed a full minute to locate the Blowout price and 1 minute 20 seconds to complete booking. Tester 2 eventually used the staff calendar, but it took about two minutes and was described as confusing. "
    "Those results made small presentation changes more important than adding another feature. I prioritized visible price badges, a three-step booking explanation, and a status summary with clearer staff actions because each change had high impact and low implementation effort. "
    "I rejected changes for the service-navigation and appointment-information comments because those tasks were completed quickly and neither tester identified a real problem. I also postponed further staff-service-form polishing because adding a service already took less than one minute. "
    "The AI assistant sped up the iteration by drafting reusable CSS and organizing the status-summary logic. It slowed me down when a proposed redesign became larger than the evidence justified, so I rejected the idea of replacing the table with a full calendar grid. Reviewing the suggestions against the original feedback kept the work focused and testable."
)
doc.add_paragraph(reflection)
doc.add_paragraph(f"Word count: {len(reflection.split())}")

# AI log
doc.add_page_break()
add_heading(doc, "AI Log")
ai_headers = ["Prompt written", "What the AI produced", "Decision", "Why"]
ai_rows = [
    ["The tester needed 60 seconds to find a service price. Make prices scannable without changing the booking route.", "Price-badge markup and reusable CSS for service cards.", "Kept", "The focused visual change directly addressed feedback #2 and preserved the existing flow."],
    ["The booking task felt slow. Add lightweight guidance that explains the stages, business hours, and staff confirmation.", "A three-step guide, an explanatory callout, and prices in the selector.", "Changed", "I kept the guidance but avoided adding JavaScript because the prototype did not need it."],
    ["The staff calendar was confusing. Summarize statuses and clarify which action comes next without changing the workflow rules.", "Status counts, badges, instructions, and clearer button labels.", "Kept", "It improved scanning while leaving the validated status transitions unchanged."],
    ["Replace the appointment table with a full visual calendar grid.", "A larger calendar-layout redesign with new date grouping.", "Rejected", "The feedback supported clearer status scanning, not a high-effort scheduling-system redesign."],
]
table = doc.add_table(rows=1, cols=4)
for cell, text in zip(table.rows[0].cells, ai_headers):
    cell.text = text
for values in ai_rows:
    cells = table.add_row().cells
    for cell, text in zip(cells, values):
        cell.text = text
style_table(table, font_size=8.5)

add_heading(doc, "Submission Checklist")
for item in (
    "At least six numbered feedback items with sources",
    "A decision and one-sentence reason for every item",
    "Three do-now changes in separate feedback-numbered commits",
    "Before and after screenshots for all three changes",
    "Tag v0.2 pushed and release notes reference feedback numbers",
    "Reflection is between 150 and 250 words",
    "AI log includes kept, changed, and rejected suggestions",
    "GitHub repository and release links are included",
):
    doc.add_paragraph(f"✓ {item}")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
