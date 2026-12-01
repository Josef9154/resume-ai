from pathlib import Path
import re

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Flowable, HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "static" / "Joseph-Rochelle-Resume.pdf"
BANNER = ROOT / "static" / "ai-portfolio-banner.png"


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


class VisualBanner(Flowable):
    """Cropped AI portfolio artwork with deterministic branded overlays."""
    def __init__(self, width=7.2 * inch, height=1.70 * inch):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, availWidth, availHeight):
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#080b0c"))
        canvas.roundRect(0, 0, self.width, self.height, 12, fill=1, stroke=0)
        canvas.saveState()
        path = canvas.beginPath()
        path.roundRect(0, 0, self.width, self.height, 12)
        canvas.clipPath(path, stroke=0, fill=0)
        if BANNER.exists():
            image = ImageReader(str(BANNER))
            iw, ih = image.getSize()
            scale = max(self.width / iw, self.height / ih)
            draw_w, draw_h = iw * scale, ih * scale
            canvas.drawImage(image, (self.width - draw_w) / 2, (self.height - draw_h) / 2, draw_w, draw_h, mask="auto")
        canvas.setFillColor(colors.Color(0, 0, 0, alpha=0.22))
        canvas.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        canvas.setFillAlpha(1)
        canvas.setFillColor(colors.HexColor("#050909"))
        canvas.rect(0, 0, 4.42 * inch, self.height, fill=1, stroke=0)
        canvas.restoreState()
        canvas.setFillColor(colors.HexColor("#8ae8c2"))
        canvas.setFont("Helvetica-Bold", 6.8)
        canvas.drawString(0.30 * inch, self.height - 0.62 * inch, "EXECUTIVE & TECHNICAL PORTFOLIO")
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 11.5)
        canvas.drawString(0.30 * inch, self.height - 0.88 * inch, "ARTIFICIAL INTELLIGENCE")
        canvas.drawString(0.30 * inch, self.height - 1.08 * inch, "APPLIED SCIENCE &")
        canvas.setFillColor(colors.HexColor("#8ae8c2"))
        canvas.drawString(0.30 * inch, self.height - 1.28 * inch, "ENTERPRISE TRANSFORMATION")
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(0.30 * inch, 0.21 * inch, "JOSEPH ROCHELLE  |  VIRTUAL RESUME")
        canvas.restoreState()


def build():
    styles = getSampleStyleSheet()
    header_name = ParagraphStyle("HeaderName", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=21, leading=24, textColor=colors.white, spaceAfter=2)
    header_role = ParagraphStyle("HeaderRole", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=12, textColor="#d7f1e7", spaceAfter=2)
    header_contact = ParagraphStyle("HeaderContact", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor="#ffffff")
    header_url = ParagraphStyle("HeaderUrl", parent=styles["Normal"], fontName="Helvetica", fontSize=7.5, leading=9, textColor="#d7f1e7")
    heading = ParagraphStyle("Heading", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor="#174d42", spaceBefore=8, spaceAfter=5, leftIndent=6, borderPadding=(3, 5, 3, 5), backColor="#e7f2ed", borderColor="#79b99d", borderWidth=0, keepWithNext=True)
    subheading = ParagraphStyle("Subheading", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor="#203a35", spaceBefore=4, spaceAfter=2, keepWithNext=True)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.6, leading=10.8, textColor="#202d2c", spaceAfter=3)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=12, firstLineIndent=-8, bulletIndent=0, spaceAfter=2)
    education_degree = ParagraphStyle("EducationDegree", parent=body, fontName="Helvetica-Bold", fontSize=8.9, leading=10.6, textColor="#174d42", spaceBefore=4, spaceAfter=1, keepWithNext=True)
    education_detail = ParagraphStyle("EducationDetail", parent=body, fontName="Helvetica-Oblique", fontSize=8.3, leading=9.8, textColor="#4f625d", spaceAfter=1, keepWithNext=True)
    education_honor = ParagraphStyle("EducationHonor", parent=body, fontName="Helvetica-BoldOblique", fontSize=8.3, leading=9.8, textColor="#657e72", spaceAfter=2)

    lines = [ascii_text(line.rstrip()) for line in (ROOT / "resume_download.txt").read_text(encoding="utf-8").splitlines()]
    header = Table([[paragraph("Joseph Rochelle, PhD", header_name)], [paragraph("VIRTUAL RESUME  |  AI, STRATEGY, ORCHESTRATION, INVESTMENT & GOVERNANCE", header_role)], [paragraph("Jrochelle1056@outlook.com  |  +1 931 257 1056", header_contact)], [paragraph("https://api.mycodeexperience.com/JosephRochelle/", header_url)]], colWidths=[7.2 * inch])
    header.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#174d42")), ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 12), ("BOTTOMPADDING", (0, 0), (-1, 0), 2), ("TOPPADDING", (0, 1), (-1, 1), 1), ("BOTTOMPADDING", (0, 1), (-1, 1), 2), ("TOPPADDING", (0, 2), (-1, 2), 2), ("BOTTOMPADDING", (0, 2), (-1, 2), 2), ("TOPPADDING", (0, 3), (-1, 3), 0), ("BOTTOMPADDING", (0, 3), (-1, 3), 8)]))
    story = [VisualBanner(), Spacer(1, 8), header, Spacer(1, 8)]
    skip = {"NAME: Joseph Rochelle, PhD", "JOSEPH ROCHELLE, PhD", "AI, Strategy, Orchestration, Investment & Governance Leader", "Jrochelle1056@outlook.com | +1 931 257 1056"}
    in_education = False
    for raw in lines:
        line = raw.strip()
        if not line or line in skip:
            continue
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

    doc = SimpleDocTemplate(str(OUTPUT), pagesize=LETTER, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.50 * inch, bottomMargin=0.48 * inch, title="Joseph Rochelle Virtual Resume", author="Joseph Rochelle")
    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)


if __name__ == "__main__":
    build()
