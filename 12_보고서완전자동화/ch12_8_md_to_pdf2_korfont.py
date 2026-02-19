# ch12_8_md_to_pdf.py
# 12회차: 최종 MD를 PDF로 변환(이미지 포함 + 한글 폰트)
#
# 목적(강의자료 관점):
# - 12회차의 마무리는 "보고서 파일로 배포 가능한 형태(PDF)"까지 자동 생성하는 것입니다.
# - ReportLab 기본 폰트는 한글이 깨질 수 있으므로, TTF 한글 폰트를 등록해 사용합니다.
# - Markdown을 '최소 규칙'으로 해석해 PDF로 렌더링합니다(제목/본문/불릿/이미지).
#
# 입력: report/ch12_report.md
# 출력: report/ch12_report.pdf
#
# 준비(권장):
#   ch12/
#     fonts/
#       NotoSansKR-Regular.ttf   (필수)
#       NotoSansKR-Bold.ttf      (선택)
#
# 실행:
#   python ch12_8_md_to_pdf2_korfont.py --font_regular NanumGothic.ttf --font_bold NanumGothicBold.ttf

import os
import re
import argparse

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def ensure_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)


def register_korean_fonts(project_root: str,
                          regular_name: str = "KR",
                          bold_name: str = "KR-Bold",
                          regular_file: str = "NotoSansKR-Regular.ttf",
                          bold_file: str = "NotoSansKR-Bold.ttf") -> tuple[str, str]:
    """
    프로젝트 내부 fonts/ 폴더에서 한글 폰트를 찾아 등록합니다.
    - regular은 필수
    - bold는 선택(없으면 regular로 대체)
    """
    font_dir = os.path.join(project_root, "fonts")
    regular_path = os.path.join(font_dir, regular_file)
    bold_path = os.path.join(font_dir, bold_file)

    if not os.path.exists(regular_path):
        raise FileNotFoundError(
            "한글 폰트(Regular)가 없습니다.\n"
            f"- 기대 경로: {regular_path}\n"
            "해결: ch12/fonts/ 폴더에 TTF 폰트를 넣어주세요.\n"
            "예) NotoSansKR-Regular.ttf 또는 NanumGothic.ttf"
        )

    # 폰트 등록
    pdfmetrics.registerFont(TTFont(regular_name, regular_path))

    if os.path.exists(bold_path):
        pdfmetrics.registerFont(TTFont(bold_name, bold_path))
    else:
        # Bold 없으면 Regular로 대체 등록
        pdfmetrics.registerFont(TTFont(bold_name, regular_path))

    return regular_name, bold_name


def md_to_story(md_text: str, md_dir: str, font_regular: str, font_bold: str):
    """
    아주 단순한 마크다운 파서:
    - '# '  : H1
    - '## ' : H2
    - '- '  : bullet
    - '![alt](path)' : image (상대경로는 md 파일 위치 기준)
    - 그 외: body 문단
    """
    styles = getSampleStyleSheet()

    h1 = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        spaceAfter=10,
        fontName=font_bold,
    )
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        spaceBefore=10,
        spaceAfter=6,
        fontName=font_bold,
    )
    body = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        leading=14,
        fontName=font_regular,
    )
    bullet = ParagraphStyle(
        "Bullet",
        parent=styles["BodyText"],
        leftIndent=14,
        bulletIndent=6,
        leading=14,
        fontName=font_regular,
    )

    story = []
    lines = md_text.splitlines()

    img_pat = re.compile(r"!\[.*?\]\((.*?)\)")

    for line in lines:
        line = line.rstrip()

        if not line:
            story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):
            story.append(Paragraph(escape_xml(line[2:].strip()), h1))
            continue

        if line.startswith("## "):
            story.append(Paragraph(escape_xml(line[3:].strip()), h2))
            continue

        m = img_pat.search(line)
        if m:
            rel = m.group(1).strip()
            # MD 파일이 있는 폴더(md_dir) 기준으로 상대경로 해석
            img_path = os.path.normpath(os.path.join(md_dir, rel))

            if os.path.exists(img_path):
                max_w = A4[0] - 2.5 * cm  # 좌/우 여백 감안
                img = RLImage(img_path)
                iw, ih = img.imageWidth, img.imageHeight

                if iw > max_w:
                    scale = max_w / float(iw)
                    img.drawWidth = iw * scale
                    img.drawHeight = ih * scale

                story.append(img)
                story.append(Spacer(1, 10))
            else:
                story.append(Paragraph(escape_xml(f"[이미지 경로를 찾을 수 없음] {rel}"), body))
            continue

        if line.startswith("- "):
            txt = line[2:].strip()
            story.append(Paragraph(escape_xml(f"• {txt}"), bullet))
            continue

        story.append(Paragraph(escape_xml(line), body))

    return story


def escape_xml(s: str) -> str:
    """
    ReportLab Paragraph는 내부적으로 XML-like 마크업을 해석하므로,
    최소한의 특수문자 escape가 필요합니다.
    """
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default="report/ch12_report.md")
    ap.add_argument("--out", default="report/ch12_report.pdf")
    ap.add_argument("--font_regular", default="NotoSansKR-Regular.ttf")
    ap.add_argument("--font_bold", default="NotoSansKR-Bold.ttf")
    args = ap.parse_args()

    ensure_dir(args.out)

    md_path = args.md
    md_dir = os.path.dirname(md_path) or "."

    # ch12 프로젝트 루트:
    # (./ch12_8... 실행 기준으로 현재 작업 디렉토리는 프로젝트 루트가 가장 깔끔)
    project_root = os.getcwd()

    # 한글 폰트 등록
    font_regular, font_bold = register_korean_fonts(
        project_root=project_root,
        regular_name="KR",
        bold_name="KR-Bold",
        regular_file=args.font_regular,
        bold_file=args.font_bold,
    )

    with open(md_path, "r", encoding="utf-8") as f:
        md = f.read()

    doc = SimpleDocTemplate(
        args.out,
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Auto Report",
    )

    story = md_to_story(md, md_dir=md_dir, font_regular=font_regular, font_bold=font_bold)
    doc.build(story)

    print("OK saved:", args.out)


if __name__ == "__main__":
    main()
