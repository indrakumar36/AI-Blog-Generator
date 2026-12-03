"""SEO optimization, keyword density calculation, meta tags, and recommendations."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

import pandas as pd

from src.content_analyzer import ContentAnalyzer
from src.nlp_processor import NLPProcessor


class SEOOptimizer:
    """Evaluates blog content for on-page SEO and generates metadata assets."""

    def __init__(
        self,
        nlp_processor: Optional[NLPProcessor] = None,
        content_analyzer: Optional[ContentAnalyzer] = None,
    ) -> None:
        self.nlp = nlp_processor or NLPProcessor()
        self.analyzer = content_analyzer or ContentAnalyzer(self.nlp)

    def generate_meta_description(
        self,
        topic: str,
        keywords: List[str],
        tone: str = "Professional",
        max_length: int = 158,
    ) -> str:
        """Generate a concise, keyword-rich meta description within search engine limits."""
        kw_list = [k for k in keywords if k.lower() != topic.lower()][:3]
        kw_phrase = ", ".join(kw_list) if kw_list else "key strategies and best practices"

        if tone == "Friendly":
            draft = (
                f"Explore {topic} with clear examples and actionable tips on {kw_phrase}. "
                f"Start applying practical ideas today."
            )
        elif tone == "Educational":
            draft = (
                f"Learn {topic} step by step. Understand {kw_phrase}, core concepts, "
                f"and real-world workflows in this structured guide."
            )
        elif tone == "Conversational":
            draft = (
                f"Curious about {topic}? Discover what actually works with {kw_phrase} "
                f"and how to put it into practice right away."
            )
        else:
            draft = (
                f"A comprehensive guide to {topic} covering {kw_phrase}, "
                f"proven frameworks, and measurable implementation strategies."
            )

        if len(draft) <= max_length:
            return draft

        # Trim cleanly on word boundary
        trimmed = draft[: max_length - 3].rsplit(" ", 1)[0].rstrip(",.;:")
        return f"{trimmed}..."

    def generate_seo_tags(
        self,
        topic: str,
        keywords: List[str],
        domain: str = "",
        max_tags: int = 10,
    ) -> List[str]:
        """Generate clean, deduplicated SEO tags from topic, keywords, and domain."""
        tags: List[str] = []
        seen = set()

        def _add(tag: str) -> None:
            cleaned = re.sub(r"\s+", " ", tag.strip().lower())
            cleaned = re.sub(r"[^a-z0-9\s-]", "", cleaned)
            if cleaned and len(cleaned) >= 2 and cleaned not in seen:
                seen.add(cleaned)
                tags.append(cleaned)

        _add(topic)
        for kw in keywords:
            _add(kw)
        if domain:
            for part in re.split(r"[&,/]", domain):
                if part.strip():
                    _add(part.strip())
        _add(f"{topic} guide")
        _add(f"{topic} best practices")
        return tags[:max_tags]

    def generate_image_prompt(
        self,
        topic: str,
        template_name: str,
        tone: str,
        keywords: List[str],
    ) -> str:
        """Create a descriptive AI image generation prompt for a blog hero banner."""
        visual_keywords = ", ".join(keywords[:4]) if keywords else topic
        style_map = {
            "Professional": "clean editorial vector illustration, modern corporate palette, navy and teal accents",
            "Friendly": "warm isometric flat illustration, inviting pastel and coral tones, soft lighting",
            "Educational": "structured infographic-style editorial art, crisp geometry, blueprint blue and amber",
            "Conversational": "modern minimalist digital collage, vibrant gradient lighting, dynamic composition",
        }
        style = style_map.get(tone, style_map["Professional"])
        return (
            f"16:9 blog header illustration representing '{topic}' ({template_name} article), "
            f"incorporating subtle visual metaphors for {visual_keywords}, {style}, "
            f"high resolution, balanced whitespace, no embedded text or watermarks."
        )

    def calculate_keyword_frequency(
        self,
        content: str,
        target_keywords: List[str],
    ) -> pd.DataFrame:
        """Compute exact keyword occurrence counts and percentage density as a DataFrame."""
        if not content or not content.strip():
            return pd.DataFrame(columns=["Keyword", "Occurrences", "Density (%)", "Status"])

        plain = self.nlp.strip_markdown(content).lower()
        words = self.nlp.tokenize_words(content, alpha_only=True)
        total_words = max(1, len(words))

        unique_targets: List[str] = []
        seen = set()
        for kw in target_keywords:
            norm = kw.strip().lower()
            if norm and norm not in seen:
                seen.add(norm)
                unique_targets.append(norm)

        rows = []
        for kw in unique_targets:
            pattern = r"\b" + re.escape(kw) + r"\b"
            occurrences = len(re.findall(pattern, plain))
            kw_word_len = max(1, len(kw.split()))
            density = round((occurrences * kw_word_len / total_words) * 100, 2)

            if occurrences == 0:
                status = "Missing"
            elif density < 0.4:
                status = "Low"
            elif density <= 2.8:
                status = "Optimal"
            else:
                status = "High (Reduce)"

            rows.append(
                {
                    "Keyword": kw,
                    "Occurrences": occurrences,
                    "Density (%)": density,
                    "Status": status,
                }
            )

        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values(by=["Occurrences", "Density (%)"], ascending=False).reset_index(drop=True)
        return df

    def evaluate_seo(
        self,
        title: str,
        content: str,
        topic: str,
        target_keywords: List[str],
        meta_description: str = "",
    ) -> Dict[str, object]:
        """Score content on key on-page SEO criteria and produce actionable recommendations."""
        if not content or not content.strip():
            raise ValueError("Blog content cannot be empty for SEO analysis.")

        stats = self.analyzer.analyze(content)
        keyword_df = self.calculate_keyword_frequency(content, target_keywords)
        word_count: int = int(stats["word_count"])  # type: ignore[arg-type]
        headings: Dict[str, int] = stats["heading_counts"]  # type: ignore[assignment]
        readability: Dict[str, object] = stats["readability"]  # type: ignore[assignment]

        primary_kw = (target_keywords[0] if target_keywords else topic).strip().lower()
        title_clean = title.strip()
        if not title_clean:
            h1_match = re.search(r"^#\s+(.+)$", content, flags=re.MULTILINE)
            title_clean = h1_match.group(1).strip() if h1_match else topic

        checks: List[Dict[str, object]] = []
        recommendations: List[str] = []
        score = 0

        # 1. Title length & primary keyword check (20 pts)
        title_len = len(title_clean)
        title_has_kw = primary_kw in title_clean.lower() or all(
            t in title_clean.lower() for t in primary_kw.split()[:2]
        )
        if 35 <= title_len <= 70 and title_has_kw:
            score += 20
            checks.append({
                "check": "SEO Title Optimization",
                "passed": True,
                "detail": f"Title length is {title_len} chars and includes '{primary_kw}'.",
            })
        else:
            partial = 10 if (title_has_kw or 30 <= title_len <= 75) else 0
            score += partial
            checks.append({
                "check": "SEO Title Optimization",
                "passed": False,
                "detail": f"Title is {title_len} chars; keyword present: {title_has_kw}.",
            })
            if not title_has_kw:
                recommendations.append(f"Include the primary keyword '{primary_kw}' naturally in the H1 title.")
            if title_len < 35 or title_len > 70:
                recommendations.append("Keep your title between 35 and 70 characters to prevent SERP truncation.")

        # 2. Content depth / word count (20 pts)
        if word_count >= 550:
            score += 20
            checks.append({
                "check": "Content Depth (Word Count)",
                "passed": True,
                "detail": f"{word_count} words provides strong topical depth.",
            })
        elif word_count >= 300:
            score += 12
            checks.append({
                "check": "Content Depth (Word Count)",
                "passed": False,
                "detail": f"{word_count} words (aim for 550+ words for stronger ranking).",
            })
            recommendations.append("Expand body sections with concrete examples to reach at least 550–800 words.")
        else:
            score += 5
            checks.append({
                "check": "Content Depth (Word Count)",
                "passed": False,
                "detail": f"Only {word_count} words detected (too thin for competitive SEO).",
            })
            recommendations.append("Add structured H2/H3 sections and detailed explanations to exceed 550 words.")

        # 3. Heading hierarchy (15 pts)
        has_h1 = headings["h1"] >= 1
        has_h2 = headings["h2"] >= 3
        has_h3 = headings["h3"] >= 1
        if has_h1 and has_h2 and has_h3:
            score += 15
            checks.append({
                "check": "Heading Hierarchy (H1/H2/H3)",
                "passed": True,
                "detail": f"H1: {headings['h1']}, H2: {headings['h2']}, H3: {headings['h3']}.",
            })
        else:
            score += (5 if has_h1 else 0) + (5 if has_h2 else 0)
            checks.append({
                "check": "Heading Hierarchy (H1/H2/H3)",
                "passed": False,
                "detail": f"H1: {headings['h1']}, H2: {headings['h2']}, H3: {headings['h3']}.",
            })
            recommendations.append("Use one H1 title, at least three H2 sections, and supporting H3 subheadings.")

        # 4. Keyword density & secondary coverage (20 pts)
        primary_density = 0.0
        covered_count = 0
        if not keyword_df.empty:
            match_row = keyword_df[keyword_df["Keyword"] == primary_kw]
            if not match_row.empty:
                primary_density = float(match_row.iloc[0]["Density (%)"])
            covered_count = int((keyword_df["Occurrences"] > 0).sum())

        density_ok = 0.4 <= primary_density <= 2.8
        coverage_ratio = covered_count / max(1, len(keyword_df))
        if density_ok and coverage_ratio >= 0.6:
            score += 20
            checks.append({
                "check": "Keyword Density & Coverage",
                "passed": True,
                "detail": f"Primary density: {primary_density}%; {covered_count}/{len(keyword_df)} target keywords used.",
            })
        else:
            pts = (10 if density_ok else 4) + (6 if coverage_ratio >= 0.5 else 2)
            score += pts
            checks.append({
                "check": "Keyword Density & Coverage",
                "passed": False,
                "detail": f"Primary density: {primary_density}%; {covered_count}/{len(keyword_df)} target keywords used.",
            })
            if primary_density < 0.4:
                recommendations.append(f"Use '{primary_kw}' a few more times in headings and early paragraphs (target 0.5%–2.5%).")
            elif primary_density > 2.8:
                recommendations.append(f"Reduce repetition of '{primary_kw}' ({primary_density}%) to avoid keyword stuffing.")
            if coverage_ratio < 0.6:
                recommendations.append("Weave missing secondary keywords naturally into subheadings or bullet lists.")

        # 5. Meta description quality (10 pts)
        if not meta_description:
            meta_description = self.generate_meta_description(topic, target_keywords)
        meta_len = len(meta_description.strip())
        if 110 <= meta_len <= 160 and (primary_kw in meta_description.lower() or topic.lower() in meta_description.lower()):
            score += 10
            checks.append({
                "check": "Meta Description Quality",
                "passed": True,
                "detail": f"Meta description is {meta_len} chars with primary topic coverage.",
            })
        else:
            score += 5
            checks.append({
                "check": "Meta Description Quality",
                "passed": False,
                "detail": f"Meta description length is {meta_len} chars (recommended: 120–160 chars).",
            })
            recommendations.append("Keep your meta description between 120 and 160 characters with a clear call to action.")

        # 6. Readability & scannability (15 pts)
        flesch = float(readability["flesch_reading_ease"])  # type: ignore[arg-type]
        has_bullets = bool(re.search(r"^\s*[-*+]\s+", content, flags=re.MULTILINE))
        para_count = int(stats["paragraph_count"])  # type: ignore[arg-type]
        if flesch >= 45 and has_bullets and para_count >= 4:
            score += 15
            checks.append({
                "check": "Readability & Formatting",
                "passed": True,
                "detail": f"Flesch score {flesch}, {para_count} paragraphs, bulleted lists included.",
            })
        else:
            pts = (7 if flesch >= 40 else 3) + (4 if has_bullets else 0) + (4 if para_count >= 4 else 1)
            score += pts
            checks.append({
                "check": "Readability & Formatting",
                "passed": False,
                "detail": f"Flesch score {flesch}, bullets present: {has_bullets}, paragraphs: {para_count}.",
            })
            if flesch < 45:
                recommendations.append("Shorten long sentences and simplify dense phrasing to improve readability.")
            if not has_bullets:
                recommendations.append("Add bulleted lists to break up dense text and improve reader scannability.")

        score = max(0, min(100, score))
        if score >= 90:
            grade = "A+"
        elif score >= 80:
            grade = "A"
        elif score >= 70:
            grade = "B"
        elif score >= 60:
            grade = "C"
        else:
            grade = "D"

        if not recommendations:
            recommendations.append("Strong on-page SEO! Consider adding internal links and a custom visual diagram before publishing.")

        return {
            "seo_score": score,
            "grade": grade,
            "title_evaluated": title_clean,
            "meta_description": meta_description,
            "seo_tags": self.generate_seo_tags(topic, target_keywords),
            "keyword_table": keyword_df,
            "checks": checks,
            "recommendations": recommendations,
            "stats": stats,
        }
