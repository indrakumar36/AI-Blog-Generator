"""Core AI Blog Generator engine.

Combines NLTK topic analysis, structured template rendering, tone adaptation,
optional external LLM enhancement, and JSON persistence/export utilities.
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import requests

from src.content_analyzer import ContentAnalyzer
from src.nlp_processor import NLPProcessor
from src.seo_optimizer import SEOOptimizer

DEFAULT_TEMPLATES_PATH = Path(__file__).resolve().parent.parent / "data" / "templates.json"
DEFAULT_HISTORY_PATH = Path(__file__).resolve().parent.parent / "data" / "generated_blogs.json"
DEFAULT_OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"


class BlogGenerator:
    """Generates SEO-optimized, structured Markdown blog posts from any topic."""

    def __init__(
        self,
        templates_path: Optional[Path] = None,
        history_path: Optional[Path] = None,
        nlp_processor: Optional[NLPProcessor] = None,
    ) -> None:
        self.templates_path = Path(templates_path or DEFAULT_TEMPLATES_PATH)
        self.history_path = Path(history_path or DEFAULT_HISTORY_PATH)
        self.nlp = nlp_processor or NLPProcessor()
        self.analyzer = ContentAnalyzer(self.nlp)
        self.seo = SEOOptimizer(self.nlp, self.analyzer)
        self.config = self._load_templates()

    def _load_templates(self) -> Dict[str, object]:
        """Load blog templates and tone profiles from JSON."""
        if not self.templates_path.exists():
            raise FileNotFoundError(f"Template configuration not found at {self.templates_path}")
        with self.templates_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if "templates" not in data or "tones" not in data:
            raise ValueError("Invalid templates.json schema: missing 'templates' or 'tones'.")
        return data

    def get_available_templates(self) -> List[str]:
        """Return supported blog template names."""
        return list(self.config["templates"].keys())  # type: ignore[union-attr]

    def get_available_tones(self) -> List[str]:
        """Return supported writing tone profiles."""
        return list(self.config["tones"].keys())  # type: ignore[union-attr]

    def generate_titles(
        self,
        topic: str,
        template_name: str = "Informational",
        keywords: Optional[List[str]] = None,
    ) -> List[str]:
        """Generate multiple attractive SEO titles for the given topic and template."""
        templates: Dict[str, dict] = self.config["templates"]  # type: ignore[assignment]
        if template_name not in templates:
            raise ValueError(f"Unsupported template '{template_name}'. Choose from {list(templates.keys())}.")

        topic_clean = topic.strip()
        kw_list = keywords or self.nlp.analyze_topic(topic_clean)["keywords"]  # type: ignore[index]
        kw1 = kw_list[1] if len(kw_list) > 1 else kw_list[0]
        kw2 = kw_list[2] if len(kw_list) > 2 else kw1

        patterns: List[str] = templates[template_name]["title_patterns"]
        return [p.format(topic=topic_clean, kw1=kw1.title(), kw2=kw2.title()) for p in patterns]

    def generate_outline(
        self,
        topic: str,
        template_name: str = "Informational",
        keywords: Optional[List[str]] = None,
    ) -> List[Dict[str, object]]:
        """Generate a structured H2/H3 outline for the chosen template."""
        templates: Dict[str, dict] = self.config["templates"]  # type: ignore[assignment]
        if template_name not in templates:
            raise ValueError(f"Unsupported template '{template_name}'.")

        topic_clean = topic.strip()
        kw_list = keywords or self.nlp.analyze_topic(topic_clean)["keywords"]  # type: ignore[index]
        kw1 = kw_list[1] if len(kw_list) > 1 else kw_list[0]
        kw2 = kw_list[2] if len(kw_list) > 2 else kw1
        kw3 = kw_list[3] if len(kw_list) > 3 else kw1

        outline: List[Dict[str, object]] = []
        for sec in templates[template_name]["sections"]:
            heading = sec["heading"].format(
                topic=topic_clean,
                kw1=kw1.title(),
                kw2=kw2.title(),
                kw3=kw3.title(),
            )
            subs = [
                sub.format(topic=topic_clean, kw1=kw1.title(), kw2=kw2.title(), kw3=kw3.title())
                for sub in sec.get("subsections", [])
            ]
            outline.append({
                "heading": heading,
                "subsections": subs,
                "role": sec["role"],
            })
        return outline

    @staticmethod
    def _domain_examples(domain: str) -> List[str]:
        """Return concrete, domain-tailored example bullets without over-repeating topic."""
        lower_dom = domain.lower()
        if "artificial intelligence" in lower_dom or "data" in lower_dom:
            return [
                "Automating routine sorting, scoring, and text summaries in daily workflows.",
                "Pairing clean training datasets with steady human review and clear rules.",
                "Tracking speed, error rates, and real business outcomes after launch.",
            ]
        if "software" in lower_dom:
            return [
                "Breaking large programs into small, clean, testable modules with clear inputs.",
                "Using automated unit tests, code checks, and version control to catch bugs early.",
                "Measuring speed early so apps stay fast and easy to maintain as traffic grows.",
            ]
        if "marketing" in lower_dom:
            return [
                "Matching every campaign message to real buyer questions and search intent.",
                "Testing headlines, page layouts, and clear calls to action with A/B tests.",
                "Reviewing search traffic, click rates, and signups at the end of each week.",
            ]
        if "cybersecurity" in lower_dom:
            return [
                "Using least-privilege access, strong encryption, and multi-factor login checks.",
                "Running regular system scans and team response drills before issues strike.",
                "Watching system logs in real time so strange activity is spotted fast.",
            ]
        return [
            "Setting clear, simple goals before scaling new tools across a whole team.",
            "Writing down repeatable steps so results stay steady from week to week.",
            "Collecting user feedback early to guide smart, low-risk updates.",
        ]

    def _build_section_body(
        self,
        role: str,
        topic: str,
        keywords: List[str],
        domain: str,
        tone_profile: Dict[str, object],
        subsections: List[str],
        section_idx: int,
    ) -> str:
        """Compose clear, varied, SEO-balanced prose and bullets for each section role."""
        transitions: List[str] = tone_profile["transition_phrases"]  # type: ignore[assignment]
        t_phrase = transitions[section_idx % len(transitions)]

        kw_pool = [k for k in keywords if k.lower() != topic.lower()]
        kw1 = kw_pool[0] if len(kw_pool) > 0 else "core methods"
        kw2 = kw_pool[1] if len(kw_pool) > 1 else kw1
        kw3 = kw_pool[2] if len(kw_pool) > 2 else kw2
        kw4 = kw_pool[3] if len(kw_pool) > 3 else kw1
        kw5 = kw_pool[4] if len(kw_pool) > 4 else kw3
        kw6 = kw_pool[5] if len(kw_pool) > 5 else kw4
        examples = self._domain_examples(domain)

        lines: List[str] = []

        if role == "context":
            lines.append(
                f"{t_phrase} {topic} has grown from a niche skill into a core part of modern "
                f"{domain.lower()}. Teams that focus on {kw1} and {kw2} get steadier results. "
                f"They link daily tasks to clear goals rather than chasing quick trends."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"At its heart, this practice blends {kw1} with clear, repeatable steps. "
                    f"Good teams define inputs, limits, and checks before they scale up. "
                    f"That habit keeps projects smooth and easy to audit."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"When used well, these methods save hours of manual work each week. "
                    f"They boost {kw2}, cut avoidable errors, and make {kw3} far simpler for new members."
                )
            lines.extend([
                "",
                f"- **Clear goals:** Tie every project to one real problem worth solving.",
                f"- **Steady habits:** Standardize how {kw1} and {kw4} are reviewed each week.",
                f"- **Real metrics:** Track helpful outcomes like {kw5} instead of vanity numbers.",
            ])

        elif role == "preparation":
            lines.append(
                f"Before building your {topic} workflow, check that your tools, files, and team roles are ready. "
                f"Simple prep work up front saves hours of rework later. It also helps everyone share the same plan."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"Start by reviewing the basics of {kw1} and spotting where {kw2} adds the most value. "
                    f"A short checklist aligns the whole group on scope, timeline, and quality rules."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"Pick tools that match your team size today instead of adding extra weight on day one. "
                    f"Clean setups make {kw3} and {kw4} easy to inspect, test, and update."
                )
            lines.extend([""] + [f"- {ex}" for ex in examples[:2]])

        elif role == "steps":
            lines.append(
                f"With your prep complete, follow these three steps to move {topic} from an early idea to steady value."
            )
            step_bodies = [
                (
                    f"Set one crisp goal built around {kw1}. Write down what success looks like in plain numbers, "
                    f"such as time saved, fewer mistakes, or stronger {kw2}. Clear targets keep every choice focused."
                ),
                (
                    f"Build a small working draft that tests {kw2} and {kw3} from start to finish. "
                    f"Keep each part modular so you can spot slow steps, fix edge cases, and verify {kw4} early."
                ),
                (
                    f"Once your draft runs smoothly, gather real feedback and compare results with your goal. "
                    f"Tune one piece at a time—especially {kw5} and {kw6}—so you always know what helped."
                ),
            ]
            for idx, sub in enumerate(subsections):
                lines.append(f"\n### {sub}")
                lines.append(step_bodies[idx % len(step_bodies)])

        elif role == "pitfalls":
            lines.append(
                f"{t_phrase} even strong projects slow down when teams skip basic checks. "
                f"Spotting common traps early keeps your work on schedule and protects {kw5}."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"One common trap is scaling {kw1} before checking core quality. "
                    f"Messy inputs, unclear owners, or missing {kw2} tests grow fast once volume rises."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.extend([
                    "Use these simple safeguards to keep results steady over time:",
                    "",
                    f"- **Test early:** Run {kw1} on tricky edge cases before wide rollout.",
                    f"- **Write short notes:** Keep clear records of {kw2} settings and key choices.",
                    f"- **Review often:** Check {kw3}, {kw4}, and {kw6} on a regular schedule.",
                ])

        elif role.startswith("point_"):
            point_idx = int(role.split("_")[1])
            point_angles = [
                (
                    f"Every lasting workflow in {topic} rests on clean basics in {kw1}. "
                    f"When teams skip core steps and rush to advanced tricks, output quality swings wildly "
                    f"and becomes hard to fix."
                ),
                (
                    f"Added complexity rarely leads to better results on its own. Focusing on plain targets "
                    f"for {kw2} lets teams compare choices fairly and skip tools nobody needs."
                ),
                (
                    f"Manual handoffs create slow spots and small mistakes. Automating routine checks "
                    f"for {kw3} frees up time for deeper thinking, creative work, and smart planning."
                ),
                (
                    f"{t_phrase} lasting progress relies on quick feedback loops. "
                    f"Watching quality scores, user notes, and {kw4} catches tiny drops before users notice."
                ),
                (
                    f"Real gains appear when ideas move from side tests into daily team habits. "
                    f"Share short guides and checklists so new teammates learn {kw5} and {kw6} fast."
                ),
            ]
            lines.append(point_angles[(point_idx - 1) % len(point_angles)])
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"Teams that excel here pair {kw1} and {kw5} with weekly reviews. "
                    + examples[(point_idx - 1) % len(examples)]
                )
            if point_idx == 5:
                lines.extend([
                    "",
                    f"- **Core habit:** Keep work tied to clear {kw2} and {kw3} goals.",
                    f"- **Weekly check:** Audit {kw4} and {kw5} after each work cycle.",
                    f"- **Shared playbook:** Document lessons on {kw6} for future projects.",
                ])

        elif role == "approaches":
            lines.append(
                f"When choosing a path for {topic}, most teams weigh two broad styles based on budget, "
                f"team size, and speed needs. Seeing how {kw4} and {kw5} shift across each path makes "
                f"the trade-offs clear."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"A lean setup aims for fast launch and simple rules. It fits early pilots, small groups, "
                    f"and fast tests of {kw2} without heavy setup work."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"An advanced setup invests more time upfront in {kw1}, custom tuning, and {kw3}. "
                    f"While it takes deeper skill and steady {kw6} care, it handles heavy load with ease."
                )

        elif role == "criteria":
            lines.append(
                "To compare options fairly, score each choice on real daily factors instead of marketing claims."
            )
            criteria_texts = [
                f"Check setup time, guide quality, and how fast new staff learn {kw1} and {kw4}.",
                f"Measure speed, steady output, and how smoothly the system adapts to new {kw2} tasks.",
                f"Count ongoing upkeep, review time, and long-term {kw3} costs—not only day-one price.",
            ]
            for idx, sub in enumerate(subsections):
                lines.append(f"\n### {sub}")
                lines.append(criteria_texts[idx % len(criteria_texts)])
            lines.extend([
                "",
                "- **Time to launch:** How fast can a small group ship a useful first version?",
                "- **Growth room:** Will the workflow stay steady when traffic grows tenfold?",
                f"- **Clear oversight:** Does it offer simple visibility into {kw5} and {kw6}?",
            ])

        elif role == "decision":
            lines.append(
                f"{t_phrase} the best pick for {topic} is one your team can run well today "
                f"while keeping room to grow next quarter."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"Pick a lean path when goals are still shifting and fast learning around {kw1} "
                    f"and {kw5} counts more than deep custom features."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"Move to a full-scale {topic} setup once workflows settle, usage rises, and firm "
                    f"{kw2}, {kw3}, or {kw6} rules become vital."
                )

        elif role == "definition":
            lines.append(
                f"{topic} covers the methods, tools, and habits used to solve real tasks in {domain.lower()}. "
                f"Seeing how {kw1} and {kw2} work together turns broad ideas into useful daily skills."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    "Rather than acting as one lone tool, it works as a linked chain. "
                    "Data is gathered, checked, shaped, and turned into clear actions."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"In day-to-day work, {kw1} and {kw5} connect raw facts to timely choices, "
                    f"helping teams act with greater clarity."
                )

        elif role == "mechanics":
            lines.append(
                f"{t_phrase} looking inside the workflow shows how raw inputs become clean, dependable results."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.append(
                    f"Most workflows follow three linked stages: clean intake, core work driven by {kw1}, "
                    f"and a final check for accuracy before output leaves the system."
                )
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.extend([
                    f"Here is how {kw2} keeps quality high across every stage:",
                    "",
                    f"- **Clean inputs:** Filtering noise early boosts {kw1} and {kw5} accuracy.",
                    f"- **Smart tuning:** Updating rules keeps the system ready for fresh patterns.",
                    f"- **Quality reviews:** Spot checks guard {kw3}, {kw4}, and {kw6}.",
                ])

        elif role == "applications":
            lines.append(
                f"Across many fields, {topic} has moved out of test labs and into daily operations that deliver real value."
            )
            if subsections:
                lines.append(f"\n### {subsections[0]}")
                lines.extend([""] + [f"- {ex}" for ex in examples])
            if len(subsections) > 1:
                lines.append(f"\n### {subsections[1]}")
                lines.append(
                    f"While these tools bring faster speed and stronger {kw2}, teams still need clean data, "
                    f"clear {kw5} rules, and active human checks to catch edge cases."
                )

        elif role == "future":
            lines.append(
                f"{t_phrase} the next wave of progress centers on smoother links, stronger {kw3}, "
                f"and friendlier tools. Teams that build solid habits today—around {kw1}, {kw4}, and {kw6}—"
                f"will adapt quickly as industry standards evolve."
            )

        elif role == "conclusion":
            closing_lead = str(tone_profile["closing_lead"]).format(topic=topic)
            lines.append(closing_lead)
            lines.append(
                f"\nBy keeping {kw1}, {kw2}, and steady review at the center of your plan, "
                f"you build lasting value that scales cleanly over time."
            )

        return "\n".join(lines).strip()

    def _try_external_llm(
        self,
        topic: str,
        template_name: str,
        tone: str,
        keywords: List[str],
        api_key: str,
        provider: str = "openai",
    ) -> Optional[str]:
        """Optionally enhance generation via external Generative AI API when configured."""
        if not api_key or not api_key.strip():
            return None

        prompt = (
            f"Write a well-structured, SEO-optimized blog post in Markdown about '{topic}'.\n"
            f"Template format: {template_name}\n"
            f"Tone: {tone}\n"
            f"Target keywords to weave in naturally: {', '.join(keywords)}\n"
            f"Include one H1 title, clear H2 and H3 headings, bullet points, an introduction, "
            f"informative body sections, and a concise conclusion (700-950 words)."
        )

        try:
            if provider.lower() == "gemini":
                url = (
                    "https://generativelanguage.googleapis.com/v1beta/models/"
                    f"gemini-2.0-flash:generateContent?key={api_key.strip()}"
                )
                resp = requests.post(
                    url,
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                    timeout=20,
                )
                if resp.ok:
                    data = resp.json()
                    return data["candidates"][0]["content"]["parts"][0]["text"]
            else:
                resp = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key.strip()}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": "You are an expert SEO content writer."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.7,
                    },
                    timeout=20,
                )
                if resp.ok:
                    data = resp.json()
                    return data["choices"][0]["message"]["content"]
        except Exception:
            return None
        return None

    def generate_blog(
        self,
        topic: str,
        template_name: str = "Informational",
        tone: str = "Professional",
        custom_keywords: Optional[List[str]] = None,
        selected_title: Optional[str] = None,
        api_key: Optional[str] = None,
        api_provider: str = "openai",
    ) -> Dict[str, object]:
        """Generate a complete SEO-optimized blog post with metadata and analytics."""
        analysis = self.nlp.analyze_topic(topic)
        clean_topic = str(analysis["topic"])
        domain = str(analysis["domain"])

        templates: Dict[str, dict] = self.config["templates"]  # type: ignore[assignment]
        tones: Dict[str, dict] = self.config["tones"]  # type: ignore[assignment]

        if template_name not in templates:
            raise ValueError(f"Invalid template '{template_name}'. Valid options: {list(templates.keys())}")
        if tone not in tones:
            raise ValueError(f"Invalid tone '{tone}'. Valid options: {list(tones.keys())}")

        keywords: List[str] = list(analysis["keywords"])  # type: ignore[arg-type]
        if custom_keywords:
            merged: List[str] = []
            seen = set()
            for k in [clean_topic.lower()] + [c.strip().lower() for c in custom_keywords if c.strip()] + keywords:
                if k and k not in seen:
                    seen.add(k)
                    merged.append(k)
            keywords = merged[:10]

        titles = self.generate_titles(clean_topic, template_name, keywords)
        chosen_title = selected_title.strip() if selected_title and selected_title.strip() else titles[0]
        outline = self.generate_outline(clean_topic, template_name, keywords)
        tone_profile = tones[tone]

        effective_key = (api_key or os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()
        generation_engine = "NLTK + Structured Template Engine"
        markdown_content: Optional[str] = None

        if effective_key:
            provider = api_provider
            if not api_key and os.getenv("GEMINI_API_KEY") and not os.getenv("OPENAI_API_KEY"):
                provider = "gemini"
            llm_output = self._try_external_llm(
                clean_topic, template_name, tone, keywords, effective_key, provider=provider
            )
            if llm_output and len(llm_output.strip()) > 200:
                markdown_content = llm_output.strip()
                generation_engine = f"External Generative AI ({provider.title()})"

        if markdown_content is None:
            intro_lead = str(tone_profile["intro_lead"]).format(topic=clean_topic)
            kw1 = keywords[1] if len(keywords) > 1 else keywords[0]
            kw2 = keywords[2] if len(keywords) > 2 else kw1

            doc_parts: List[str] = [
                f"# {chosen_title}",
                "",
                (
                    f"{intro_lead} In this {template_name.lower()} article, we break down the core pillars of "
                    f"**{clean_topic}**—including {kw1}, {kw2}, and clear steps you can apply right away."
                ),
            ]

            for idx, sec in enumerate(outline):
                doc_parts.append("")
                doc_parts.append(f"## {sec['heading']}")
                doc_parts.append("")
                body = self._build_section_body(
                    role=str(sec["role"]),
                    topic=clean_topic,
                    keywords=keywords,
                    domain=domain,
                    tone_profile=tone_profile,
                    subsections=list(sec["subsections"]),  # type: ignore[arg-type]
                    section_idx=idx,
                )
                doc_parts.append(body)

            markdown_content = "\n".join(doc_parts).strip()

        meta_description = self.seo.generate_meta_description(clean_topic, keywords, tone=tone)
        image_prompt = self.seo.generate_image_prompt(clean_topic, template_name, tone, keywords)
        seo_report = self.seo.evaluate_seo(
            title=chosen_title,
            content=markdown_content,
            topic=clean_topic,
            target_keywords=keywords,
            meta_description=meta_description,
        )

        blog_id = uuid.uuid4().hex[:10]
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        plain_text = self.export_plain_text(markdown_content)

        return {
            "id": blog_id,
            "created_at": created_at,
            "topic": clean_topic,
            "domain": domain,
            "search_intent": analysis["search_intent"],
            "template": template_name,
            "tone": tone,
            "generation_engine": generation_engine,
            "title": chosen_title,
            "alternative_titles": titles,
            "keywords": keywords,
            "outline": outline,
            "meta_description": seo_report["meta_description"],
            "seo_tags": seo_report["seo_tags"],
            "image_prompt": image_prompt,
            "markdown_content": markdown_content,
            "plain_text_content": plain_text,
            "seo_score": seo_report["seo_score"],
            "seo_grade": seo_report["grade"],
            "seo_checks": seo_report["checks"],
            "seo_recommendations": seo_report["recommendations"],
            "keyword_frequency": seo_report["keyword_table"].to_dict(orient="records"),
            "stats": seo_report["stats"],
        }

    def export_plain_text(self, markdown_content: str) -> str:
        """Convert Markdown blog content into clean, readable plain text."""
        text = re.sub(r"^#{1,6}\s+", "", markdown_content, flags=re.MULTILINE)
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
        text = re.sub(r"\*(.*?)\*", r"\1", text)
        text = re.sub(r"`([^`]*)`", r"\1", text)
        return text.strip()

    def save_output_files(self, blog_record: Dict[str, object], outputs_dir: Optional[Path] = None) -> Dict[str, str]:
        """Write generated blog to outputs/ as both .md and .txt files."""
        target_dir = Path(outputs_dir or DEFAULT_OUTPUTS_DIR)
        target_dir.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^a-z0-9]+", "_", str(blog_record["topic"]).lower()).strip("_")[:40] or "blog"
        filename_base = f"{slug}_{blog_record['id']}"

        md_path = target_dir / f"{filename_base}.md"
        txt_path = target_dir / f"{filename_base}.txt"

        md_path.write_text(str(blog_record["markdown_content"]), encoding="utf-8")
        txt_path.write_text(str(blog_record["plain_text_content"]), encoding="utf-8")
        return {"markdown_path": str(md_path), "text_path": str(txt_path)}

    def load_history(self) -> List[Dict[str, object]]:
        """Load saved blog records from JSON storage."""
        if not self.history_path.exists():
            return []
        try:
            raw = self.history_path.read_text(encoding="utf-8").strip()
            if not raw:
                return []
            data = json.loads(raw)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def save_to_history(self, blog_record: Dict[str, object]) -> List[Dict[str, object]]:
        """Persist a generated blog record to JSON storage (deduplicated by ID)."""
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        history = self.load_history()
        history = [item for item in history if item.get("id") != blog_record.get("id")]
        history.insert(0, blog_record)
        self.history_path.write_text(
            json.dumps(history, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return history

    def delete_from_history(self, blog_id: str) -> List[Dict[str, object]]:
        """Remove a specific blog record by ID from JSON history."""
        history = [item for item in self.load_history() if item.get("id") != blog_id]
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history_path.write_text(
            json.dumps(history, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return history
