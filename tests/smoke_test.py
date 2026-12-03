"""Quick smoke test for AI Blog Generator core modules and 5 sample topics."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.blog_generator import BlogGenerator
from src.content_analyzer import ContentAnalyzer
from src.nlp_processor import NLPProcessor
from src.seo_optimizer import SEOOptimizer


def main() -> int:
    nlp = NLPProcessor(auto_download=False)
    analyzer = ContentAnalyzer(nlp)
    seo = SEOOptimizer(nlp, analyzer)
    gen = BlogGenerator(nlp_processor=nlp)

    # Clear previous history and generate 5 clean topic blogs across all templates & tones
    history_file = ROOT / "data" / "generated_blogs.json"
    history_file.write_text("[]", encoding="utf-8")

    samples = [
        ("Cybersecurity", "How-to Guide", "Professional"),
        ("Digital Marketing", "Comparison", "Conversational"),
        ("Python Programming", "Listicle", "Friendly"),
        ("Machine Learning", "How-to Guide", "Educational"),
        ("Artificial Intelligence", "Informational", "Professional"),
    ]

    for topic, template, tone in samples:
        blog = gen.generate_blog(topic=topic, template_name=template, tone=tone)
        assert blog["title"], f"Empty title for {topic}"
        assert blog["stats"]["word_count"] >= 350, f"Low word count for {topic}: {blog['stats']['word_count']}"
        assert blog["stats"]["readability"]["flesch_reading_ease"] > 0, f"Zero readability for {topic}"
        assert blog["seo_score"] >= 70, f"Low SEO score for {topic}: {blog['seo_score']}"
        gen.save_to_history(blog)
        gen.save_output_files(blog, ROOT / "outputs")
        print(
            f"[OK] {topic} | {template} / {tone} | "
            f"Words={blog['stats']['word_count']} | "
            f"Flesch={blog['stats']['readability']['flesch_reading_ease']} | "
            f"SEO={blog['seo_score']}/100 ({blog['seo_grade']})"
        )

    # Quick invalid input check
    try:
        gen.generate_blog("   ")
        raise AssertionError("Expected ValueError for blank topic")
    except ValueError:
        print("[OK] Blank topic validation raised ValueError as expected")

    # Quick standalone SEO check
    audit = seo.evaluate_seo(
        title="Guide to Artificial Intelligence Basics",
        content=blog["markdown_content"],
        topic="Artificial Intelligence",
        target_keywords=blog["keywords"],
        meta_description=blog["meta_description"],
    )
    assert audit["seo_score"] >= 70
    print(f"[OK] Standalone SEOAnalyzer verified (score={audit['seo_score']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
