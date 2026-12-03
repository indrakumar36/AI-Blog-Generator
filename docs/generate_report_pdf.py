"""Generate a clean 2-page PDF version of the Internship Project Report."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_pdf(output_path: Path) -> None:
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "Meta",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#0284C7"),
        spaceAfter=12,
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=10,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9.8,
        leading=14,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )

    story = [
        Paragraph("AI Blog Generator — Internship Project Report", title_style),
        Paragraph(
            "Data Alcott Systems | Task ID: AI-CM-001 | Student Code: DAS015038 | "
            "Domain: Content Creation & Marketing – Generative AI",
            meta_style,
        ),
        Paragraph("1. Executive Summary", h2_style),
        Paragraph(
            "The AI Blog Generator is an end-to-end Python and Natural Language Processing (NLP) web "
            "application built with Streamlit, NLTK, Pandas, and Matplotlib. Engineered to run reliably "
            "without a database or mandatory paid API key (with optional OpenAI/Gemini support), it transforms "
            "any user topic into a structured, SEO-optimized, readable Markdown article.",
            body_style,
        ),
        Paragraph("2. Key Implemented Features", h2_style),
        Paragraph(
            "• <b>Topic Analysis &amp; Keyword Extraction:</b> NLTK tokenization, stopword removal, domain "
            "classification, search intent detection, and FreqDist keyword ranking.<br/>"
            "• <b>Multi-Template &amp; Multi-Tone Generation:</b> 4 templates (How-to Guide, Listicle, "
            "Comparison, Informational) and 4 tones (Professional, Friendly, Educational, Conversational).<br/>"
            "• <b>SEO &amp; Readability Optimization:</b> Flesch Reading Ease, Flesch-Kincaid Grade Level, "
            "keyword density evaluation, meta description &amp; SEO tag generation, hero image prompts, and "
            "a 0–100 on-page SEO audit score.<br/>"
            "• <b>Interactive Dashboard &amp; Export:</b> 5-page Streamlit UI with Dark/Light themes, "
            "Matplotlib charts, JSON history persistence, and Markdown/Plain Text downloads.",
            body_style,
        ),
        Paragraph("3. System Architecture", h2_style),
    ]

    arch_table = Table(
        [
            ["Module / File", "Primary Responsibility"],
            ["src/nlp_processor.py", "NLTK tokenization, stopword removal, FreqDist, domain detection, readability"],
            ["src/blog_generator.py", "Template/tone loading, title & outline generation, prose assembly, JSON/file export"],
            ["src/content_analyzer.py", "Word/sentence/paragraph/heading counts, reading time, Pandas frequency tables"],
            ["src/seo_optimizer.py", "On-page SEO scoring (0–100), keyword density checks, meta tags & image prompts"],
            ["app.py", "5-page Streamlit dashboard (Home, Generate, SEO Analyzer, History, About) + themes"],
        ],
        colWidths=[2.0 * inch, 5.0 * inch],
    )
    arch_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(arch_table)
    story.append(Spacer(1, 8))
    story.append(Paragraph("4. Verification Results Across 5 Required Topics", h2_style))

    test_table = Table(
        [
            ["Topic", "Template", "Tone", "Words", "Flesch Ease", "SEO Score"],
            ["Cybersecurity", "How-to Guide", "Professional", "634", "49.29", "100/100 (A+)"],
            ["Machine Learning", "How-to Guide", "Educational", "626", "60.27", "90/100 (A+)"],
            ["Python Programming", "Listicle", "Friendly", "526", "53.21", "82/100 (A)"],
            ["Digital Marketing", "Comparison", "Conversational", "514", "51.09", "82/100 (A)"],
            ["Artificial Intelligence", "Informational", "Professional", "415", "33.14", "78/100 (B)"],
        ],
        colWidths=[1.6 * inch, 1.2 * inch, 1.15 * inch, 0.75 * inch, 0.95 * inch, 1.35 * inch],
    )
    test_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0284C7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("ALIGN", (3, 1), (5, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(test_table)
    story.append(Spacer(1, 8))
    story.append(Paragraph("5. Conclusion", h2_style))
    story.append(
        Paragraph(
            "The AI Blog Generator fulfills all technical, analytical, UI/UX, and documentation "
            "specifications for Data Alcott Systems Internship Task AI-CM-001. All core workflows—topic "
            "analysis, multi-template content generation, SEO scoring, JSON persistence, and file export—"
            "operate reliably offline with zero database dependencies.",
            body_style,
        )
    )

    doc.build(story)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "PROJECT_REPORT.pdf"
    build_pdf(out)
    print(f"Generated {out}")
