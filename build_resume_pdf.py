from pathlib import Path
import re

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Image as ReportLabImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "static" / "Joseph-Rochelle-Resume.pdf"


def ascii_text(value: str) -> str:
    return (value.replace("–", "-").replace("—", "-").replace("’", "'").replace("“", '"').replace("”", '"'))


def paragraph(text: str, style: ParagraphStyle) -> Paragraph:
    safe = ascii_text(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(safe, style)


def draw_footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColorRGB(0.30, 0.40, 0.38)
    canvas.drawString(0.65 * inch, 0.42 * inch, "Joseph Rochelle - Virtual Resume")
    canvas.drawRightString(7.85 * inch, 0.42 * inch, f"Page {document.page}")
    canvas.restoreState()


def build():
    styles = getSampleStyleSheet()
    header_name = ParagraphStyle("HeaderName", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=21, leading=24, textColor=colors.white, spaceAfter=2)
    header_role = ParagraphStyle("HeaderRole", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=12, textColor="#d7f1e7", spaceAfter=2)
    header_contact = ParagraphStyle("HeaderContact", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor="#ffffff")
    heading = ParagraphStyle("Heading", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor="#174d42", spaceBefore=8, spaceAfter=5, leftIndent=6, borderPadding=(3, 5, 3, 5), backColor="#e7f2ed", borderColor="#79b99d", borderWidth=0, keepWithNext=True)
    subheading = ParagraphStyle("Subheading", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor="#203a35", spaceBefore=4, spaceAfter=2, keepWithNext=True)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.6, leading=10.8, textColor="#202d2c", spaceAfter=3)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=12, firstLineIndent=-8, bulletIndent=0, spaceAfter=2)
    education_degree = ParagraphStyle("EducationDegree", parent=body, fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor="#174d42", spaceBefore=5, spaceAfter=1, keepWithNext=True)
    education_detail = ParagraphStyle("EducationDetail", parent=body, fontName="Helvetica-Oblique", fontSize=8.6, leading=10.8, textColor="#4f625d", spaceAfter=1, keepWithNext=True)
    education_honor = ParagraphStyle("EducationHonor", parent=body, fontName="Helvetica-BoldOblique", fontSize=8.6, leading=10.8, textColor="#657e72", spaceAfter=3)

    lines = [ascii_text(line.rstrip()) for line in (ROOT / "resume_download.txt").read_text(encoding="utf-8").splitlines()]
    header_text = Table([[paragraph("Joseph Rochelle, PhD", header_name)], [paragraph("VIRTUAL RESUME  |  AI, STRATEGY, ORCHESTRATION, INVESTMENT & GOVERNANCE", header_role)], [paragraph("Jrochelle1056@outlook.com  |  +1 931 257 1056", header_contact)]], colWidths=[6.05 * inch])
    header_text.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, 0), 12), ("BOTTOMPADDING", (0, 0), (-1, 0), 2), ("TOPPADDING", (0, 1), (-1, 1), 1), ("BOTTOMPADDING", (0, 1), (-1, 1), 2), ("TOPPADDING", (0, 2), (-1, 2), 2), ("BOTTOMPADDING", (0, 2), (-1, 2), 11)]))
    profile_photo = ReportLabImage(str(ROOT / "static" / "profile.png"), width=0.72 * inch, height=0.96 * inch, mask="auto")
    header = Table([[header_text, profile_photo]], colWidths=[6.15 * inch, 1.05 * inch], rowHeights=[1.16 * inch])
    header.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#174d42")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0), ("LEFTPADDING", (1, 0), (1, 0), 0), ("RIGHTPADDING", (1, 0), (1, 0), 12), ("TOPPADDING", (1, 0), (1, 0), 0), ("BOTTOMPADDING", (1, 0), (1, 0), 0)]))
    story = [header, Spacer(1, 8)]
    skip = {"NAME: Joseph Rochelle, PhD", "JOSEPH ROCHELLE, PhD", "AI, Strategy, Orchestration, Investment & Governance Leader", "Jrochelle1056@outlook.com | +1 931 257 1056"}
    in_education = False
    for raw in lines:
        line = raw.strip()
        if not line or line in skip:
            continue
        if line == "ENTREPRENEURIAL EXPERIENCE:":
            story.append(PageBreak())
        if line == "EDUCATION:":
            in_education = True
        if line == "CERTIFICATIONS & EXTRAS:":
            in_education = False
        if line.startswith("-"):
            story.append(paragraph("- " + line[1:].strip(), bullet))
        elif re.fullmatch(r"[A-Z][A-Z0-9 &/(),.'+-]{3,}", line):
            label = line.rstrip(":")
            story.append(paragraph(label.title() if label not in {"AI", "ML", "DL"} else label, heading))
        elif in_education and "|" in line:
            story.append(paragraph(line, education_detail))
        elif in_education and (line.startswith("GPA:") or "cum laude" in line.lower() or line.startswith("Delta Mu Delta")):
            story.append(paragraph(line, education_honor))
        elif in_education:
            story.append(paragraph(line, education_degree))
        elif line.endswith(":") and len(line) < 90:
            story.append(paragraph(line[:-1], subheading))
        else:
            story.append(paragraph(line, body))

    doc = SimpleDocTemplate(str(OUTPUT), pagesize=LETTER, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.55 * inch, bottomMargin=0.65 * inch, title="Joseph Rochelle Virtual Resume", author="Joseph Rochelle")
    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)


if __name__ == "__main__":
    build()
