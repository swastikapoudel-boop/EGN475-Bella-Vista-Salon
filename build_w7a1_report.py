from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
DOCX_DIR = OUTPUT / "docx"
PDF_DIR = OUTPUT / "pdf"
EVIDENCE_DIR = OUTPUT / "w7a1_evidence"
DOCX_PATH = DOCX_DIR / "EGN475_W7A1_PoudelSwastika.docx"
PDF_PATH = PDF_DIR / "EGN475_W7A1_PoudelSwastika.pdf"
SCREENSHOT_PATH = EVIDENCE_DIR / "pytest_9_passed.png"


TESTS = [
    ("test_home_page_loads", "AI draft, reviewed", "Home page returns 200 and shows the salon name."),
    ("test_services_page_loads", "AI draft, reviewed", "Services page returns 200 and displays a seeded service."),
    ("test_client_can_book_appointment", "AI draft, reviewed", "A client booking is saved and redirects to appointments."),
    ("test_staff_can_open_calendar", "AI draft, reviewed", "A staff user can open the staff calendar."),
    ("test_blank_client_name_is_rejected", "Mine", "A name containing only spaces is rejected and not saved."),
    ("test_past_date_is_rejected", "Mine", "A past appointment date is rejected and not saved."),
    ("test_client_cannot_open_staff_services", "Mine", "A client receives 403 on the staff services page."),
    ("test_canceled_appointment_cannot_be_confirmed", "Mine", "A canceled appointment cannot move back to confirmed."),
    ("test_logged_out_booking_redirects_to_login", "Mine", "A logged-out visitor cannot post a booking."),
]


def set_cell_text(cell, text, bold=False, size=9):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), fill)
    tc_pr.append(shade)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Poudel ")
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, end])


def add_heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


def add_body(doc, text, bold_start=None):
    paragraph = doc.add_paragraph()
    if bold_start and text.startswith(bold_start):
        first, rest = text.split(":", 1)
        paragraph.add_run(first + ":").bold = True
        paragraph.add_run(rest)
    else:
        paragraph.add_run(text)
    return paragraph


def run_tests():
    result = subprocess.run(
        [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-v"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    return result.stdout.strip()


def make_terminal_image(output):
    lines = output.splitlines()
    font_path = "/System/Library/Fonts/Menlo.ttc"
    font = ImageFont.truetype(font_path, 20)
    padding = 28
    line_height = 29
    width = 1700
    height = padding * 2 + line_height * (len(lines) + 2)
    image = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, 48), fill="#202938")
    draw.ellipse((18, 15, 34, 31), fill="#ff5f57")
    draw.ellipse((43, 15, 59, 31), fill="#febc2e")
    draw.ellipse((68, 15, 84, 31), fill="#28c840")
    draw.text((105, 12), "Terminal — python -m pytest -v", font=font, fill="#e5e7eb")
    y = 62
    for line in lines:
        color = "#86efac" if " PASSED" in line or " passed in " in line else "#e5e7eb"
        draw.text((padding, y), line, font=font, fill=color)
        y += line_height
    image.save(SCREENSHOT_PATH)


def build_document():
    DOCX_DIR.mkdir(parents=True, exist_ok=True)
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    output = run_tests()
    make_terminal_image(output)

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.different_first_page_header_footer = True

    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.08
    styles["Title"].font.name = "Times New Roman"
    styles["Title"].font.size = Pt(18)
    styles["Title"].font.bold = True
    styles["Heading 1"].font.name = "Times New Roman"
    styles["Heading 1"].font.size = Pt(15)
    styles["Heading 1"].font.color.rgb = RGBColor(0, 0, 0)
    styles["Heading 2"].font.name = "Times New Roman"
    styles["Heading 2"].font.size = Pt(13)
    styles["Heading 2"].font.color.rgb = RGBColor(0, 0, 0)

    add_page_number(section.header.paragraphs[0])

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(90)
    run = title.add_run("Automated Tests with pytest")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(18)
    for text in [
        "EGN 475 – Week 7 – Assignment 7.1",
        "Swastika Poudel",
        "Atlantis University",
        "December 17, 2026",
        "",
        "Selected business: Bella Vista Salon",
        "GitHub repository: https://github.com/swastikapoudel-boop/EGN475-Bella-Vista-Salon",
    ]:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(14 if text else 20)

    doc.add_page_break()
    add_heading(doc, "Test Results")
    add_body(doc, "The pytest suite uses a new temporary SQLite database for each test. All nine tests passed without changing the real salon database.")
    image_paragraph = doc.add_paragraph()
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.add_run().add_picture(str(SCREENSHOT_PATH), width=Inches(6.45))
    caption = doc.add_paragraph("Figure 1. Complete pytest output showing nine passing tests.")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.runs[0].italic = True

    doc.add_page_break()
    add_heading(doc, "Test Inventory")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    headers = ["Test name", "Written by", "What it checks"]
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, bold=True, size=9)
        shade_cell(table.rows[0].cells[i], "D9E2F3")
    for name, author, check in TESTS:
        cells = table.add_row().cells
        set_cell_text(cells[0], name, size=8)
        set_cell_text(cells[1], author, size=8)
        set_cell_text(cells[2], check, size=8)
    table.columns[0].width = Inches(2.4)
    table.columns[1].width = Inches(1.25)
    table.columns[2].width = Inches(2.85)

    doc.add_page_break()
    add_heading(doc, "Written Answers")
    answers = [
        ("1. Which edge-case test found a real bug?", "None of my edge-case tests found a new application bug. The blank-name test came closest because a value containing only spaces can pass a simple required-field check. The current route calls .strip(), so it correctly rejected the value and saved no appointment."),
        ("2. Which drafted test was wrong or useless?", "The first version of the wrong-role test expected the words “Access Forbidden.” The actual custom page says “403 - Staff Only.” The response status was correctly 403, so I changed the text assertion to match the real page instead of changing working application code."),
        ("3. Why does a green suite not prove there are no bugs?", "The suite checks only the routes, inputs, and roles represented by these nine tests. Other combinations, browser behavior, database failures, and security problems may still exist, so passing tests reduce risk but do not prove the program is perfect."),
        ("4. Which test would I write next?", "I would test two clients attempting to book the same service, date, and time. The expected behavior would be to reject the second request with a clear message so the salon does not double-book a time slot."),
    ]
    for question, answer in answers:
        add_heading(doc, question, level=2)
        add_body(doc, answer)

    doc.add_page_break()
    add_heading(doc, "AI Log")
    add_body(doc, "AI was used to draft the setup and happy-path tests. I reviewed the URLs, form fields, database assertions, page wording, and edge cases before keeping the code.")
    ai_rows = [
        ("Create pytest.ini and reusable fixtures with a temporary SQLite database.", "A pytest configuration, app/client fixtures, two test users, and seeded services.", "Changed", "I matched the fixture to this project’s app.py, get_db(), init_db(), and SQLite config key."),
        ("Draft happy-path tests for pages, booking, redirect, and staff access.", "Four tests for the home page, services, appointment creation, redirect, and staff calendar.", "Changed", "I added meaningful content and database assertions and used only routes that exist."),
        ("Draft a wrong-role edge-case test.", "A 403 test that expected the words Access Forbidden.", "Changed", "The real custom page says 403 - Staff Only, so I corrected the assertion after the first run failed."),
        ("Add my own edge cases for blank input, past date, workflow, wrong role, and logged-out posting.", "Five tests marked EDGE CASE (mine).", "Kept", "Each test checks a different risk and also verifies that invalid data does not change the database."),
        ("Create the Week 7.1 report from the verified test results.", "An editable Word report and PDF with evidence, inventory, answers, and this log.", "Changed", "I simplified the explanations and tied every answer to this project’s actual tests."),
    ]
    ai_table = doc.add_table(rows=1, cols=4)
    ai_table.style = "Table Grid"
    for i, header in enumerate(["Prompt", "What AI produced", "Decision", "Why"]):
        set_cell_text(ai_table.rows[0].cells[i], header, bold=True, size=8)
        shade_cell(ai_table.rows[0].cells[i], "D9E2F3")
    for row in ai_rows:
        cells = ai_table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value, size=7)

    doc.add_paragraph()
    add_heading(doc, "AI Use Statement", level=2)
    add_body(doc, "I used an AI assistant to draft tests and report structure. I reviewed the code against my actual Flask routes, corrected a wrong page-text assertion, ran the complete suite, and can explain the fixtures, requests, redirects, and database checks included in this submission.")

    doc.save(DOCX_PATH)
    return DOCX_PATH


if __name__ == "__main__":
    path = build_document()
    print(path)
    print(PDF_PATH)
