# Builds public/prompt_card.pdf (one A4 page) from card_data.py.
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.styles import ParagraphStyle
import card_data as C

NAVY = colors.HexColor("#12284a"); YEL = colors.HexColor("#f9c93c"); GREY = colors.HexColor("#f4f6fa")
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=NAVY)
body = ParagraphStyle("b", fontName="Helvetica", fontSize=11.5, leading=15)
small = ParagraphStyle("s", fontName="Helvetica", fontSize=10, leading=13, textColor=colors.HexColor("#444444"))
head = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=NAVY)

def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

out = os.path.join("public", "prompt_card.pdf")
doc = BaseDocTemplate(out, pagesize=A4, leftMargin=12*mm, rightMargin=12*mm, topMargin=12*mm, bottomMargin=12*mm,
                      title=C.TITLE, author="Research Co-Pilot Lab")
W = A4[0] - 24*mm
doc.addPageTemplates([PageTemplate(frames=[Frame(12*mm, 12*mm, W, A4[1]-24*mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)])])
story = []
top = Table([[[Paragraph(esc(C.TITLE), h1), Spacer(1, 3), Paragraph("Works in any AI tool, even when the site is down. Site: <b>%s</b>" % C.URL, body)],
              Image(os.path.join("public", "img", "qr.png"), 30*mm, 30*mm)]], colWidths=[W-34*mm, 34*mm])
top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, 0), 2.5, YEL), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
story += [top, Spacer(1, 6)]
hab = Table([[Paragraph("<b>%s.</b> %s" % (esc(h), esc(t)), body) for h, t in C.HABITS]], colWidths=[W/3]*3)
hab.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREY), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEAFTER", (0, 0), (1, 0), 3, colors.white)]))
story += [hab, Spacer(1, 6)]
cells = [[Paragraph(esc(st), head), Spacer(1, 2), Paragraph(esc(t), body)] for st, t in C.PROMPTS]
rows = [cells[i:i+2] for i in range(0, len(cells), 2)]
pt = Table(rows, colWidths=[W/2]*2)
pt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d5dbe6")), ("INNERGRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#d5dbe6")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6)]))
story += [pt, Spacer(1, 6), Paragraph("<b>Check yourself:</b> " + esc(C.CHECKS), body), Spacer(1, 3), Paragraph(esc(C.FOOT), small)]
doc.build(story)
print(out)
