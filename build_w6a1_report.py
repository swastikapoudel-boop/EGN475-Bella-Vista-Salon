from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
EVIDENCE = OUTPUT / "week6_evidence"
DOCX_PATH = OUTPUT / "docx" / "EGN475_W6A1_PoudelSwastika.docx"
REPO_URL = "https://github.com/swastikapoudel-boop/EGN475-Bella-Vista-Salon"


def set_cell_shading(cell, fill):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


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


def add_table(document, headers, rows, widths=None, font_size=9):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = header
        set_cell_shading(cell, "404040")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(font_size)

    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for column_index, value in enumerate(values):
            cells[column_index].text = str(value)
            cells[column_index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            if row_index % 2 == 1:
                set_cell_shading(cells[column_index], "F2F2F2")
            for paragraph in cells[column_index].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(font_size)
        if widths:
            for column_index, width in enumerate(widths):
                cells[column_index].width = Inches(width)

    return table


def add_figure(document, filename, caption):
    picture = document.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.add_run().add_picture(str(EVIDENCE / filename), width=Inches(6.5))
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

styles = document.styles
styles["Normal"].font.name = "Times New Roman"
styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
styles["Normal"].font.size = Pt(12)
styles["Title"].font.name = "Times New Roman"
styles["Title"].font.size = Pt(18)
styles["Title"].font.bold = True
styles["Heading 1"].font.name = "Times New Roman"
styles["Heading 1"].font.size = Pt(15)
styles["Heading 1"].font.color.rgb = RGBColor(0, 0, 0)
styles["Heading 2"].font.name = "Times New Roman"
styles["Heading 2"].font.size = Pt(13)
styles["Heading 2"].font.color.rgb = RGBColor(0, 0, 0)

for existing_section in document.sections:
    add_page_number(existing_section.header.paragraphs[0])

# Cover page
title = document.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run("Login with Two User Roles")

subtitle = document.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.add_run("EGN 475 - Week 6 - Assignment 6.1").bold = True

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

document.add_page_break()

# Implementation summary
document.add_heading("Implementation Summary", level=1)
document.add_paragraph(
    "The Bella Vista Salon prototype now supports registration, login, logout, "
    "client and staff roles, password hashing, protected routes, appointment "
    "ownership, role-based navigation, Pico CSS, and friendly 403 and 404 pages."
)

for item in [
    "New accounts are created with the client role.",
    "Passwords are stored as hashes instead of readable passwords.",
    "Guests are redirected to login before protected pages open.",
    "Clients receive a 403 response when they try to open staff pages.",
    "Clients see only appointments connected to their user ID.",
    "Staff can open the staff calendar and service administration pages.",
]:
    document.add_paragraph(item, style="List Bullet")

document.add_heading("Access Test Table", level=1)
access_rows = [
    ["Home", "Opens", "Opens", "Opens"],
    ["My appointments", "Redirects to login", "Only own records", "All appointments"],
    ["Staff calendar", "Redirects to login", "403 Forbidden", "Opens"],
    ["Services admin", "Redirects to login", "403 Forbidden", "Opens"],
    ["/does-not-exist", "Custom 404", "Custom 404", "Custom 404"],
]
add_table(
    document,
    ["Page", "Guest", "Client", "Staff"],
    access_rows,
    widths=[1.6, 1.6, 1.6, 1.6],
    font_size=9,
)

document.add_heading("Git and Test Evidence", level=1)
document.add_paragraph(
    "The Week 6 implementation is organized into eight focused commits. "
    "The automated access checks passed, including password hashing, guest "
    "redirects, client and staff permissions, custom error pages, and privacy "
    "between two different client accounts."
)

document.add_page_break()

# Written answers
document.add_heading("Written Answers", level=1)
answers = [
    (
        "1. Why do we store a password hash instead of the password?",
        "A password hash protects the original password. If a database containing "
        "plain passwords were stolen, an attacker could immediately read and reuse "
        "them. With hashes, the attacker sees long one-way values and must spend much "
        "more time trying to guess each password. The application checks a login by "
        "hashing the entered password and comparing it with the stored hash.",
    ),
    (
        "2. What is stored in the session cookie?",
        "The session stores the logged-in user's database ID. It does not store the "
        "password. A user may be able to read cookie data, but Flask signs it with the "
        "secret key. If the user changes the value, the signature no longer matches "
        "and Flask rejects it.",
    ),
    (
        "3. Why is hiding staff links not enough?",
        "A client can type a staff URL directly into the address bar even when the "
        "navigation link is hidden. The staff_required decorator provides the real "
        "protection because it checks the user's role on the server before the route "
        "runs and returns 403 for a non-staff user.",
    ),
    (
        "4. What does SECRET_KEY protect?",
        "SECRET_KEY signs Flask session cookies and helps detect tampering. If the key "
        "were published, someone could create a fake signed session and possibly "
        "pretend to be another user. The code reads the key from an environment "
        "variable and uses dev only as a local development fallback.",
    ),
]
for question, answer in answers:
    document.add_heading(question, level=2)
    document.add_paragraph(answer)

document.add_heading("AI Log", level=1)
ai_rows = [
    [
        "Add a simple users table for Bella Vista Salon with client and staff roles and hashed passwords.",
        "A users table and a user_id relationship on appointments.",
        "Changed",
        "I used the exact client/staff roles required by Option B and kept the SQL beginner-friendly.",
    ],
    [
        "Add beginner Flask routes for register, login, and logout using password hashes and sessions.",
        "Registration, credential checking, and session handling routes.",
        "Kept",
        "The routes use familiar form validation, parameterized SQL, flash messages, and redirects.",
    ],
    [
        "Protect appointment pages and staff pages with simple decorators.",
        "login_required and staff_required decorators.",
        "Changed",
        "I added a clear login flash message and made a client receive 403 on staff routes.",
    ],
    [
        "Show clients only appointments that belong to their user ID.",
        "A WHERE appointments.user_id = ? query.",
        "Kept",
        "The parameterized ownership query meets the privacy rule and is easy to explain.",
    ],
    [
        "Change the navigation menu for guests, clients, and staff.",
        "Jinja conditions based on g.user and role.",
        "Changed",
        "I used simple labels: My Appointments for clients and Staff Calendar for staff.",
    ],
    [
        "Add custom 403 and 404 pages that match the existing layout.",
        "Two small templates and Flask error handlers.",
        "Kept",
        "Both handlers return the correct HTTP status code and a helpful link home.",
    ],
]
add_table(
    document,
    ["Prompt", "AI produced", "Decision", "Why"],
    ai_rows,
    widths=[2.25, 1.65, 0.8, 2.1],
    font_size=8,
)

document.add_page_break()

# Screenshot evidence
document.add_heading("Screenshot Evidence", level=1)
document.add_paragraph(
    "The following screenshots show the required registration, login, role, "
    "authorization, redirect, and error-page checks."
)

figures = [
    ("01-register-success.png", "Figure 1. Registration succeeds and redirects to login with a confirmation message."),
    ("02-wrong-password.png", "Figure 2. A wrong password shows one general credential error."),
    ("03-client-menu.png", "Figure 3. Client navigation includes Book and My Appointments but no staff links."),
    ("04-client-403.png", "Figure 4. A logged-in client receives 403 when opening a staff-only page."),
    ("05-guest-login-redirect.png", "Figure 5. A guest opening a protected page is redirected to login."),
    ("06-staff-menu.png", "Figure 6. Staff navigation includes Staff Calendar and Manage Services."),
    ("07-custom-404.png", "Figure 7. The custom 404 page appears for an unknown address."),
]

for index, (filename, caption) in enumerate(figures):
    add_figure(document, filename, caption)
    if index != len(figures) - 1:
        document.add_page_break()

document.add_page_break()
document.add_heading("Submission Checklist", level=1)
for item in [
    "Registration validates usernames and passwords of at least eight characters.",
    "Passwords are hashed and duplicate usernames show a friendly message.",
    "Login, logout, sessions, and route decorators work as required.",
    "Clients see only their own appointments; staff pages are protected.",
    "Pico CSS, role-based navigation, and custom error pages are included.",
    "The access table, answers, AI log, screenshots, and repository link are included.",
    "The Week 6 code is organized into eight focused commits and all access tests pass.",
]:
    document.add_paragraph(item, style="List Bullet")

DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
document.save(DOCX_PATH)
print(DOCX_PATH)
