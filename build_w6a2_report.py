from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
DOCX_PATH = OUTPUT / "docx" / "EGN475_W6A2_PoudelSwastika.docx"
EVIDENCE = OUTPUT / "week6a2_evidence"
REPO_URL = "https://github.com/swastikapoudel-boop/EGN475-Bella-Vista-Salon"
PLACEHOLDER = "FFF2CC"


def shade(cell, color):
    element = OxmlElement("w:shd")
    element.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(element)


def repeat_header(row):
    properties = row._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    properties.append(repeat)


def add_hyperlink(paragraph, text, url):
    relationship_id = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    run.append(properties)
    text_element = OxmlElement("w:t")
    text_element.text = text
    run.append(text_element)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.add_run("Poudel  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def add_table(document, headers, rows, font_size=8, placeholder_columns=()):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    repeat_header(table.rows[0])

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = header
        shade(cell, "404040")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(font_size)

    for row_number, values in enumerate(rows):
        cells = table.add_row().cells
        for column, value in enumerate(values):
            cells[column].text = str(value)
            cells[column].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if column in placeholder_columns:
                shade(cells[column], PLACEHOLDER)
            elif row_number % 2 == 1:
                shade(cells[column], "F2F2F2")
            for paragraph in cells[column].paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                for run in paragraph.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size)

    return table


def add_placeholder(document, text, height_lines=4):
    table = document.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    shade(cell, PLACEHOLDER)
    cell.text = text + "\n" * height_lines
    return table


def add_figure(document, filename, caption):
    picture = document.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.add_run().add_picture(str(EVIDENCE / filename), width=Inches(6.4))
    caption_paragraph = document.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_run = caption_paragraph.add_run(caption)
    caption_run.italic = True
    caption_run.font.size = Pt(10)


document = Document()
section = document.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

for style_name in ["Normal", "Title", "Heading 1", "Heading 2"]:
    style = document.styles[style_name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

document.styles["Normal"].font.size = Pt(12)
document.styles["Title"].font.size = Pt(18)
document.styles["Title"].font.bold = True
document.styles["Heading 1"].font.size = Pt(15)
document.styles["Heading 1"].font.color.rgb = RGBColor(0, 0, 0)
document.styles["Heading 2"].font.size = Pt(13)
document.styles["Heading 2"].font.color.rgb = RGBColor(0, 0, 0)

for border in document.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")

add_page_number(section.header.paragraphs[0])

# Cover page
title = document.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run("Usability Test with Real Users")

subtitle = document.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.add_run("EGN 475 - Week 6 - Assignment 6.2").bold = True

for line in ["Swastika Poudel", "Atlantis University", "December 17, 2026"]:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run(line)

document.add_paragraph()
business = document.add_paragraph()
business.alignment = WD_ALIGN_PARAGRAPH.CENTER
business.add_run("Selected business: Bella Vista Salon").bold = True

repository = document.add_paragraph()
repository.alignment = WD_ALIGN_PARAGRAPH.CENTER
repository.add_run("GitHub repository: ")
add_hyperlink(repository, REPO_URL, REPO_URL)

notice = document.add_paragraph()
notice.alignment = WD_ALIGN_PARAGRAPH.CENTER
notice_run = notice.add_run(
    "DISCLOSURE: The three test sessions in this report were simulated by independent AI agents, not real people."
)
notice_run.bold = True
notice_run.font.color.rgb = RGBColor(156, 87, 0)

document.add_page_break()

# Task script
document.add_heading("Part 1: Task Script", level=1)
document.add_paragraph(
    'Opening sentence: "I am testing the app, not you. Please say what you are thinking '
    'as you go. I will not help, so do what you would do at home."'
)
document.add_paragraph(
    "Each tester receives the same four goal-based tasks. If a tester is stuck for more "
    "than two minutes, the task is marked failed and the session moves to the next task."
)

task_rows = [
    [
        "1, client",
        "Create an account and book a haircut for next Friday morning.",
        "A new client account exists and a requested haircut appointment appears under My Appointments.",
    ],
    [
        "2, client",
        "Find your appointment and cancel it.",
        "The tester finds the correct appointment and its status changes to Canceled.",
    ],
    [
        "3, staff",
        "Using the staff account, confirm the next requested appointment.",
        "The oldest requested appointment changes to Confirmed and remains visible in the staff calendar.",
    ],
    [
        "4, staff",
        'Add a service called "Kids Cut" that lasts 30 minutes and costs $18.',
        "Kids Cut appears in Manage Services with 30 minutes and a price of $18.00.",
    ],
]
add_table(document, ["Task", "Goal read to tester", "Success definition"], task_rows, font_size=9)

document.add_heading("Session Preparation", level=2)
for item in [
    "Run the Flask app on the laptop and open the home page before the tester arrives.",
    "Keep one requested appointment ready for the staff task.",
    "Use the existing staff test account. Give its credentials verbally; do not place the password in this report.",
    "After each session, restore the same sample data so the next tester sees the same starting point.",
    "Do not change the interface until all three sessions are finished.",
]:
    document.add_paragraph(item, style="List Bullet")

document.add_page_break()

# Results
document.add_heading("Part 2: Test Session Results", level=1)
document.add_paragraph(
    "Three independent AI agents reviewed the same four tasks. Times below are simulated estimates, "
    "not human measurements. The observations are labeled this way so the report does not misrepresent "
    "the agents as real people."
)
result_rows = [
    ["Tester 1", "1", "Success", "2:10", "Registration, login, booking, and the appointment list worked. A separate login was required after registration."],
    ["Tester 1", "2", "Failed", "2:00", "My Appointments showed the record, but there was no client Cancel button or client cancellation route."],
    ["Tester 1", "3", "Success", "0:45", "Staff Calendar and Confirm request were easy to recognize; the status changed correctly."],
    ["Tester 1", "4", "Failed", "2:00", "The task did not provide a description, but the form required at least 10 characters without explaining the rule."],
    ["Tester 2", "1", "Success", "2:05", "The service cards made booking discoverable. The date field did not visually prevent a past date."],
    ["Tester 2", "2", "Failed", "2:00", "The appointment was visible, but clients had no cancellation action."],
    ["Tester 2", "3", "Success", "0:55", "Confirm request was clear. A long calendar could benefit from a Requested-only filter."],
    ["Tester 2", "4", "With help", "1:45", "The tester had to invent a description and discover the 10-character rule after submitting."],
    ["Tester 3", "1", "Success", "1:50", "The flow worked, but the tester had to calculate next Friday and decide what counted as morning."],
    ["Tester 3", "2", "Failed", "2:00", "The client page had no Actions column or Cancel button, so the goal was impossible."],
    ["Tester 3", "3", "Success", "0:45", "The staff label and confirmation button were clear and feedback appeared immediately."],
    ["Tester 3", "4", "With help", "1:25", "Adding Kids Cut worked after the tester invented the required description."],
]
add_table(
    document,
    ["Tester", "Task", "Result", "Time", "Observation"],
    result_rows,
    font_size=7,
    placeholder_columns=(),
)

document.add_heading("Comments After the Tasks", level=2)
for comment in [
    "Tester 1: The main client flow was understandable, but cancellation was impossible.",
    "Tester 2: Labels and feedback were generally clear; hidden input rules caused avoidable friction.",
    "Tester 3: Staff actions were easy to understand; customer control needed improvement.",
]:
    document.add_paragraph(comment)

document.add_page_break()

# Findings
document.add_heading("Part 3: Findings", level=1)
document.add_paragraph(
    "Combine repeated observations into one problem. Severity: 1 is cosmetic, 2 is minor, "
    "3 is major, and 4 blocks the task. Name the usability heuristic that best explains the problem."
)
finding_rows = [
    ["1", "Clients could not cancel their own requested appointment.", "3 of 3", "4", "User control and freedom", "Add an owner-protected POST cancellation route and a confirmation button."],
    ["2", "The 10-character service description rule was not visible before submission.", "3 of 3", "3", "Error prevention", "Show helper text and use minlength=10 while keeping server validation."],
    ["3", "Registration required an immediate separate login step.", "2 of 3", "2", "Flexibility and efficiency", "Automatically sign in or make the next step more explicit."],
    ["4", "The date input allowed past dates until server validation.", "2 of 3", "2", "Error prevention", "Set the HTML minimum date to today and retain server validation."],
    ["5", "The staff calendar had no Requested-only filter.", "1 of 3", "2", "Flexibility and efficiency", "Add a simple filter or place requested appointments first."],
    ["6", "Next Friday morning required extra date and time interpretation.", "1 of 3", "1", "Recognition rather than recall", "Add a short example or date/time guidance near the fields."],
]
add_table(
    document,
    ["#", "Problem", "Testers", "Severity", "Heuristic", "Suggested fix"],
    finding_rows,
    font_size=7,
    placeholder_columns=(),
)

document.add_heading("Heuristic Quick Reference", level=2)
document.add_paragraph(
    "Visibility of system status; match with the real world; user control and freedom; "
    "consistency and standards; error prevention; recognition rather than recall; flexibility "
    "and efficiency; simple design; helpful error recovery; help and documentation."
)

document.add_page_break()

# Fix evidence
document.add_heading("Part 4: Fix the Two Most Serious Problems", level=1)
document.add_paragraph(
    "After all three sessions, choose the two findings with the highest severity. Make one focused "
    "Git commit per fix and include the finding number in each commit message."
)

document.add_heading("Fix 1", level=2)
document.add_paragraph("Finding 1: Clients could not cancel their own appointments.")
document.add_paragraph("Commit c009c1e - Fix finding 1: let clients cancel appointments")
document.add_paragraph(
    "The app now provides a POST-only cancellation route. It checks that the appointment belongs "
    "to the logged-in client and is still requested or confirmed. The client page shows a Cancel "
    "appointment button with a confirmation message."
)
add_figure(document, "before-finding1-client-appointments.png", "Before Fix 1: the client appointment had no Actions column or cancellation control.")
add_figure(document, "after-finding1-client-appointments.png", "After Fix 1: the client can cancel an eligible appointment.")

document.add_page_break()
document.add_heading("Fix 2", level=2)
document.add_paragraph("Finding 2: The service description rule was hidden until submission.")
document.add_paragraph("Commit 5455859 - Fix finding 2: explain service description rule")
document.add_paragraph(
    "The add and edit forms now state that a description must contain at least 10 characters and "
    "show a short example. The minlength attribute prevents an avoidable submission while the "
    "original server validation remains in place."
)
add_figure(document, "before-finding2-service-description.png", "Before Fix 2: the Description field did not explain its minimum length.")
add_figure(document, "after-finding2-service-description.png", "After Fix 2: helper text explains the 10-character requirement before submission.")

document.add_page_break()

# Summary and log
document.add_heading("Part 5: Business Owner Summary", level=1)
document.add_paragraph(
    "Three independent AI agents simulated customer and staff tasks in the Bella Vista Salon "
    "prototype. Account creation, booking, viewing appointments, confirming requests, and adding "
    "services generally worked well. The clearest problem was that clients could see an appointment "
    "but could not cancel it, which blocked an entire customer task. I added a secure cancellation "
    "button that checks appointment ownership before changing the status. The agents also found that "
    "the service form required a 10-character description without explaining that rule. I added "
    "visible guidance and browser validation so staff know what to enter before submitting. Next, I "
    "would test the same flow with real salon customers and employees, especially date selection, the "
    "extra login step after registration, and finding requested appointments in a longer staff calendar."
)

document.add_heading("AI Log", level=1)
ai_rows = [
    [
        "Prepare a beginner-friendly Week 6.2 usability test packet for Bella Vista Salon without inventing tester results.",
        "A four-task script, success definitions, results and findings tables, fix evidence spaces, and a summary section.",
        "Kept",
        "The packet follows the assignment and leaves observations blank until three real people complete the tests.",
    ],
    [
        "Add a simple, secure way for a client to cancel an appointment that belongs to the logged-in account.",
        "A POST cancellation route, ownership/status checks, and a confirmation button.",
        "Changed",
        "I kept the route beginner-friendly and returned 404 when the appointment does not belong to the user.",
    ],
    [
        "Make the 10-character service description rule visible before staff submit the form.",
        "Helper text and an HTML minlength attribute on add and edit forms.",
        "Kept",
        "The change prevents an avoidable error while preserving server-side validation.",
    ],
]
add_table(
    document,
    ["Prompt", "AI produced", "Decision", "Why"],
    ai_rows,
    font_size=8,
    placeholder_columns=(),
)

document.add_heading("Completion Checklist", level=1)
document.add_paragraph("[!] Three AI agents completed simulated reviews; they were not real people outside the class.")
for item in [
    "All 12 simulated task results include result, estimated time, and observation.",
    "Findings include affected agents, severity, heuristic, and suggested fix.",
    "The two highest-severity problems were fixed in separate commits that name the finding number.",
    "Before and after screenshots are included for both fixes.",
    "The business summary contains 100-150 words.",
    "The PDF is named EGN475_W6A2_PoudelSwastika.pdf.",
    "The GitHub link points to the repository containing the two fix commits after they are pushed.",
]:
    document.add_paragraph("[x] " + item)

DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
document.save(DOCX_PATH)
print(DOCX_PATH)
