from pathlib import Path
import re

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer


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
    canvas.setFillColorRGB(0.38, 0.45, 0.43)
    canvas.drawString(0.65 * inch, 0.42 * inch, "Joseph Rochelle - Virtual Resume")
    canvas.drawRightString(7.85 * inch, 0.42 * inch, f"Page {document.page}")
    canvas.restoreState()


def build():
    styles = getSampleStyleSheet()
    title = ParagraphStyle("Title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26, alignment=TA_CENTER, textColor="#24594b", spaceAfter=5)
    subtitle = ParagraphStyle("Subtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=10, leading=14, alignment=TA_CENTER, textColor="#65736f", spaceAfter=18)
    heading = ParagraphStyle("Heading", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor="#24594b", spaceBefore=12, spaceAfter=6, keepWithNext=True)
    subheading = ParagraphStyle("Subheading", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=13, textColor="#202d2c", spaceBefore=6, spaceAfter=2, keepWithNext=True)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=9, leading=12, textColor="#202d2c", spaceAfter=5)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=12, firstLineIndent=-8, bulletIndent=0, spaceAfter=3)
    small = ParagraphStyle("Small", parent=body, fontSize=8.5, leading=11)

    lines = [ascii_text(line.rstrip()) for line in (ROOT / "resume_download.txt").read_text(encoding="utf-8").splitlines()]
    story = [paragraph("Joseph Rochelle, PhD", title), paragraph("VIRTUAL RESUME", subtitle), HRFlowable(width="100%", thickness=0.8, color="#dce4df"), Spacer(1, 10)]
    skip = {"NAME: Joseph Rochelle, PhD", "JOSEPH ROCHELLE, PhD"}
    for raw in lines:
        line = raw.strip()
        if not line or line in skip:
            continue
        if line.startswith("-"):
            story.append(paragraph("- " + line[1:].strip(), bullet))
        elif re.fullmatch(r"[A-Z][A-Z0-9 &/(),.'+-]{3,}", line):
            story.append(paragraph(line.title() if line not in {"AI", "ML", "DL"} else line, heading))
        elif line.endswith(":") and len(line) < 90:
            story.append(paragraph(line[:-1], subheading))
        else:
            story.append(paragraph(line, body))

    doc = SimpleDocTemplate(str(OUTPUT), pagesize=LETTER, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.55 * inch, bottomMargin=0.65 * inch, title="Joseph Rochelle Virtual Resume", author="Joseph Rochelle")
    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)


if __name__ == "__main__":
    build()
