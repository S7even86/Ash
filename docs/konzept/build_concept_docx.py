from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "2026-09-28-ash-konzept-v1.md"
OUTPUT = ROOT / "ASH_Konzept_V1.docx"


def inline(paragraph, content):
    token = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^]]+\]\([^)]+\))")
    for part in token.split(content):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        elif part.startswith("[") and "](" in part and part.endswith(")"):
            label, url = part[1:-1].split("](", 1)
            paragraph.add_run(f"{label} ({url})")
        else:
            paragraph.add_run(part.replace("\\*", "*"))


document = Document()
section = document.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.0)

styles = document.styles
normal = styles["Normal"]
normal.font.name = "Aptos"
normal.font.size = Pt(10)
normal.font.color.rgb = RGBColor(0, 0, 0)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.12

for name, size, before, after in [
    ("Title", 20, 0, 15),
    ("Heading 1", 14, 16, 7),
    ("Heading 2", 11.5, 11, 5),
    ("Heading 3", 10.5, 9, 4),
]:
    style = styles[name]
    style.font.name = "Aptos Display" if name == "Title" else "Aptos"
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.keep_with_next = True

for name in ("List Bullet", "List Number"):
    style = styles[name]
    style.font.name = "Aptos"
    style.font.size = Pt(10)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.space_after = Pt(1)
    style.paragraph_format.line_spacing = 1.1

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.style = normal
footer.add_run("ASH Konzeptstand V1 · ")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)

paragraph_count = 0
heading_count = 0
list_count = 0
for raw in SOURCE.read_text(encoding="utf-8-sig").splitlines():
    line = raw.rstrip()
    if not line.strip() or line.strip() == "---":
        continue
    heading = re.match(r"^(#{1,6})\s+(.+)$", line)
    if heading:
        depth = len(heading.group(1))
        label = heading.group(2)
        if heading_count == 0:
            p = document.add_paragraph(style="Title")
            label = "ASH Konzeptstand V1"
        else:
            p = document.add_paragraph(style=f"Heading {min(depth, 3)}")
        inline(p, label)
        heading_count += 1
        continue
    item = re.match(r"^(\s*)([-*]|\d+\.)\s+(.+)$", line)
    if item:
        indent = min(len(item.group(1)) // 2, 3)
        kind = "List Number" if item.group(2).endswith(".") else "List Bullet"
        p = document.add_paragraph(style=kind)
        p.paragraph_format.left_indent = Cm(0.7 + indent * 0.55)
        inline(p, item.group(3))
        list_count += 1
        continue
    if line.startswith("> "):
        p = document.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Cm(0.7)
        inline(p, line[2:])
    else:
        p = document.add_paragraph(style="Normal")
        inline(p, line)
    paragraph_count += 1

document.core_properties.title = "ASH Konzeptstand V1"
document.core_properties.subject = "Spielkonzept und Lore"
document.save(OUTPUT)
print(f"{OUTPUT}|headings={heading_count}|lists={list_count}|paragraphs={paragraph_count}")
