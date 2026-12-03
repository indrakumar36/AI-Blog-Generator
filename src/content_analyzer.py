"""Content statistics, structural parsing, and Pandas-ready analytics."""

from __future__ import annotations

import math
import re
from typing import Dict, List, Optional

import pandas as pd

from src.nlp_processor import NLPProcessor


class ContentAnalyzer:
    """Computes word, sentence, paragraph, readability, and frequency metrics."""

    WORDS_PER_MINUTE = 200

    def __init__(self, nlp_processor: Optional[NLPProcessor] = None) -> None:
        self.nlp = nlp_processor or NLPProcessor()

    def count_headings(self, markdown_text: str) -> Dict[str, int]:
        """Count H1, H2, and H3 headings in Markdown content."""
        h1 = len(re.findall(r"^#\s+.+", markdown_text, flags=re.MULTILINE))
        h2 = len(re.findall(r"^##\s+.+", markdown_text, flags=re.MULTILINE))
        h3 = len(re.findall(r"^###\s+.+", markdown_text, flags=re.MULTILINE))
        return {"h1": h1, "h2": h2, "h3": h3, "total": h1 + h2 + h3}

    def count_paragraphs(self, markdown_text: str) -> int:
        """Count non-heading prose paragraphs in Markdown text."""
        if not markdown_text or not markdown_text.strip():
            return 0
        blocks = [b.strip() for b in re.split(r"\n\s*\n", markdown_text.strip()) if b.strip()]
        prose_blocks = [
            b for b in blocks
            if not b.startswith("#") and not b.startswith("```")
        ]
        return len(prose_blocks)

    def analyze(self, content: str, top_n_keywords: int = 12) -> Dict[str, object]:
        """Run complete statistical and readability analysis on blog content."""
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Content cannot be empty for analysis.")

        words = self.nlp.tokenize_words(content, alpha_only=True)
        sentences = self.nlp.tokenize_sentences(content)
        paragraph_count = self.count_paragraphs(content)
        heading_counts = self.count_headings(content)
        readability = self.nlp.compute_readability(content)
        word_freq = self.nlp.word_frequency(content, top_n=top_n_keywords, exclude_stopwords=True)

        word_count = len(words)
        unique_words = len(set(words))
        lexical_diversity = round((unique_words / word_count) * 100, 2) if word_count else 0.0
        reading_minutes = max(1, math.ceil(word_count / self.WORDS_PER_MINUTE))

        plain_text = self.nlp.strip_markdown(content)
        character_count = len(plain_text)

        return {
            "word_count": word_count,
            "unique_word_count": unique_words,
            "lexical_diversity_pct": lexical_diversity,
            "character_count": character_count,
            "sentence_count": len(sentences),
            "paragraph_count": paragraph_count,
            "heading_counts": heading_counts,
            "reading_time_minutes": reading_minutes,
            "reading_time_label": f"{reading_minutes} min read",
            "readability": readability,
            "top_keywords": word_freq,
        }

    def frequency_dataframe(self, content: str, top_n: int = 12) -> pd.DataFrame:
        """Return a Pandas DataFrame of top non-stopword keyword frequencies."""
        freq_pairs: List[tuple[str, int]] = self.nlp.word_frequency(
            content, top_n=top_n, exclude_stopwords=True
        )
        total_filtered = sum(count for _, count in self.nlp.word_frequency(
            content, top_n=1000, exclude_stopwords=True
        ))
        if not freq_pairs or total_filtered == 0:
            return pd.DataFrame(columns=["Keyword", "Frequency", "Share (%)"])

        rows = [
            {
                "Keyword": word,
                "Frequency": count,
                "Share (%)": round((count / total_filtered) * 100, 2),
            }
            for word, count in freq_pairs
        ]
        return pd.DataFrame(rows)
