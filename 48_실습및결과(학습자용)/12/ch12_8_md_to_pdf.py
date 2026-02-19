# pip install reportlab

# ch12_8_md_to_pdf.py
# 12회차: 최종 MD를 PDF로 변환(이미지 포함)
#
# 목적(강의자료 관점):
# - 12회차의 마무리는 "보고서 파일로 배포 가능한 형태(PDF)"까지 자동 생성하는 것입니다.
# - 이 파일은 Markdown을 '최소 규칙'으로 해석해 PDF로 렌더링합니다(제목/본문/불릿/이미지).
#
# 입력: report/ch12_report.md
# 출력: report/ch12_report.pdf

import os
import re
import argparse

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT

def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

def md_to_story(md_text: str, base_dir: str):
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], spaceAfter=10)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=10, spaceAfter=6)
    body = ParagraphStyle("Body", parent=styles["BodyText"], leading=14)
    bullet = ParagraphStyle("Bullet", parent=styles["BodyText"], leftIndent=14, bulletIndent=6, leading=14)

    story = []
    lines = md_text.splitlines()

    img_pat = re.compile(r"!\[.*?\]\((.*?)\)")
    for line in lines:
        line = line.rstrip()
        if not line:
            story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):
            story.append(Paragraph(line[2:].strip(), h1))
            continue
        if line.startswith("## "):
            story.append(Paragraph(line[3:].strip(), h2))
            continue

        m = img_pat.search(line)
        if m:
            rel = m.group(1).strip()
            img_path = os.path.normpath(os.path.join(base_dir, rel))
            if os.path.exists(img_path):
                # A4 가로 폭 고려(여백 포함)
                max_w = A4[0] - 2.5*cm
                img = RLImage(img_path)
                # 비율 유지 리사이즈
                iw, ih = img.imageWidth, img.imageHeight
                if iw > max_w:
                    scale = max_w / float(iw)
                    img.drawWidth = iw * scale
                    img.drawHeight = ih * scale
                story.append(img)
                story.append(Spacer(1, 10))
            else:
                story.append(Paragraph(f"[이미지 경로를 찾을 수 없음] {rel}", body))
            continue

        if line.startswith("- "):
            # 간단 불릿
            txt = line[2:].strip()
            story.append(Paragraph(f"• {txt}", bullet))
            continue

        # 일반 문장(마크다운 링크 등은 그대로 텍스트로 둠)
        # reportlab Paragraph는 일부 특수문자에 민감해서 최소 escape
        safe = (line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        story.append(Paragraph(safe, body))

    return story

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default="report/ch12_report.md")
    ap.add_argument("--out", default="report/ch12_report.pdf")
    args = ap.parse_args()

    ensure_dir(args.out)

    md_path = args.md
    base_dir = os.path.dirname(md_path) or "."

    with open(md_path, "r", encoding="utf-8") as f:
        md = f.read()

    doc = SimpleDocTemplate(
        args.out,
        pagesize=A4,
        leftMargin=1.5*cm,
        rightMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm,
        title="Auto Report"
    )

    story = md_to_story(md, base_dir=base_dir)
    doc.build(story)

    print("OK saved:", args.out)

if __name__ == "__main__":
    main()
