"""Comprehensive verification suite for AI Blog Generator (Task ID: AI-CM-001)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.blog_generator import BlogGenerator
from src.content_analyzer import ContentAnalyzer
from src.nlp_processor import NLPProcessor
from src.seo_optimizer import SEOOptimizer


class TestAIBlogGenerator(unittest.TestCase):
    """End-to-end tests across topics, templates, tones, NLP, SEO, and storage."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.nlp = NLPProcessor(auto_download=False)
        cls.analyzer = ContentAnalyzer(cls.nlp)
        cls.seo = SEOOptimizer(cls.nlp, cls.analyzer)
        cls.test_history_path = PROJECT_ROOT / "data" / "test_history_tmp.json"
        cls.generator = BlogGenerator(
            templates_path=PROJECT_ROOT / "data" / "templates.json",
            history_path=cls.test_history_path,
            nlp_processor=cls.nlp,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        if cls.test_history_path.exists():
            cls.test_history_path.unlink()

    def test_five_required_topics_and_templates_and_tones(self) -> None:
        cases = [
            ("Artificial Intelligence", "Informational", "Professional"),
            ("Machine Learning", "How-to Guide", "Educational"),
            ("Python Programming", "Listicle", "Friendly"),
            ("Digital Marketing", "Comparison", "Conversational"),
            ("Cybersecurity", "How-to Guide", "Professional"),
        ]
        for topic, template, tone in cases:
            with self.subTest(topic=topic, template=template, tone=tone):
                blog = self.generator.generate_blog(
                    topic=topic,
                    template_name=template,
                    tone=tone,
                )
                self.assertTrue(blog["title"])
                self.assertGreaterEqual(len(blog["alternative_titles"]), 5)
                self.assertGreaterEqual(len(blog["keywords"]), 5)
                self.assertIn("# ", blog["markdown_content"])
                self.assertIn("## ", blog["markdown_content"])
                self.assertIn("### ", blog["markdown_content"])

                stats = blog["stats"]
                self.assertGreaterEqual(stats["word_count"], 350)
                self.assertGreaterEqual(stats["sentence_count"], 15)
                self.assertGreaterEqual(stats["paragraph_count"], 6)
                self.assertGreaterEqual(stats["reading_time_minutes"], 2)
                self.assertGreater(stats["readability"]["flesch_reading_ease"], 0)

                # Verify sentences are not duplicated verbatim
                sentences = self.nlp.tokenize_sentences(blog["markdown_content"])
                self.assertEqual(len(sentences), len(set(sentences)), f"Duplicate sentence found in {topic}")

                # Verify SEO outputs
                self.assertGreaterEqual(blog["seo_score"], 75)
                self.assertLessEqual(len(blog["meta_description"]), 160)
                self.assertGreaterEqual(len(blog["seo_tags"]), 4)
                self.assertTrue(blog["image_prompt"])
                self.assertGreater(len(blog["keyword_frequency"]), 0)

    def test_all_template_tone_combinations(self) -> None:
        templates = self.generator.get_available_templates()
        tones = self.generator.get_available_tones()
        self.assertEqual(set(templates), {"How-to Guide", "Listicle", "Comparison", "Informational"})
        self.assertEqual(set(tones), {"Professional", "Friendly", "Educational", "Conversational"})
        for tpl in templates:
            for tone in tones:
                blog = self.generator.generate_blog("Artificial Intelligence", template_name=tpl, tone=tone)
                self.assertGreater(blog["stats"]["word_count"], 300)

    def test_invalid_inputs_raise_value_error(self) -> None:
        for bad_topic in ["", "   ", "12345", "???"]:
            with self.assertRaises(ValueError):
                self.generator.generate_blog(bad_topic)
        with self.assertRaises(ValueError):
            self.generator.generate_blog("Python Programming", template_name="InvalidTemplate")
        with self.assertRaises(ValueError):
            self.generator.generate_blog("Python Programming", tone="Sarcastic")
        with self.assertRaises(ValueError):
            self.seo.evaluate_seo("Title", "   ", "Topic", ["topic"])

    def test_history_persistence_and_exports(self) -> None:
        blog = self.generator.generate_blog("Python Programming", "Listicle", "Educational")
        self.generator.save_to_history(blog)
        loaded = self.generator.load_history()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["id"], blog["id"])

        # Export plain text should strip markdown headings
        self.assertNotIn("## ", blog["plain_text_content"])

        # Delete from history
        remaining = self.generator.delete_from_history(blog["id"])
        self.assertEqual(len(remaining), 0)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestAIBlogGenerator)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
