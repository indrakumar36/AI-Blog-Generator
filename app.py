"""AI Blog Generator - Streamlit Web Application.

Data Alcott Systems Internship | Task ID: AI-CM-001 | Student Code: DAS015038
Domain: Content Creation & Marketing - Generative AI
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.blog_generator import BlogGenerator
from src.content_analyzer import ContentAnalyzer
from src.nlp_processor import NLPProcessor
from src.seo_optimizer import SEOOptimizer

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Blog Generator | Data Alcott Systems",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"


@st.cache_resource
def get_engines() -> Dict[str, object]:
    """Initialize and cache NLP, Generator, Analyzer, and SEO engines."""
    nlp = NLPProcessor(auto_download=False)
    analyzer = ContentAnalyzer(nlp)
    seo = SEOOptimizer(nlp, analyzer)
    generator = BlogGenerator(
        templates_path=DATA_DIR / "templates.json",
        history_path=DATA_DIR / "generated_blogs.json",
        nlp_processor=nlp,
    )
    return {
        "nlp": nlp,
        "analyzer": analyzer,
        "seo": seo,
        "generator": generator,
    }


def apply_theme(theme_mode: str) -> Dict[str, str]:
    """Inject clean, responsive CSS for Dark or Light theme and return chart palette."""
    is_dark = theme_mode == "Dark"
    if is_dark:
        palette = {
            "bg": "#0B1120",
            "surface": "#111827",
            "surface_alt": "#1E293B",
            "border": "#2D3A4F",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "accent": "#38BDF8",
            "accent_2": "#818CF8",
            "success": "#34D399",
            "warning": "#FBBF24",
            "danger": "#F87171",
            "chart_bg": "#111827",
            "grid": "#263244",
        }
    else:
        palette = {
            "bg": "#F8FAFC",
            "surface": "#FFFFFF",
            "surface_alt": "#F1F5F9",
            "border": "#E2E8F0",
            "text": "#0F172A",
            "muted": "#475569",
            "accent": "#0284C7",
            "accent_2": "#4F46E5",
            "success": "#059669",
            "warning": "#D97706",
            "danger": "#DC2626",
            "chart_bg": "#FFFFFF",
            "grid": "#E2E8F0",
        }

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {palette['bg']};
            color: {palette['text']};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        [data-testid="stSidebar"] {{
            background-color: {palette['surface']};
            border-right: 1px solid {palette['border']};
        }}
        [data-testid="stSidebar"] * {{
            color: {palette['text']};
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }}
        .hero-card {{
            background: linear-gradient(135deg, {palette['surface']} 0%, {palette['surface_alt']} 100%);
            border: 1px solid {palette['border']};
            border-left: 5px solid {palette['accent']};
            border-radius: 14px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.08);
        }}
        .hero-badge {{
            display: inline-block;
            background: {palette['accent']}22;
            color: {palette['accent']};
            border: 1px solid {palette['accent']}55;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
            letter-spacing: 0.03em;
        }}
        .hero-title {{
            font-size: 1.85rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
            color: {palette['text']};
        }}
        .hero-subtitle {{
            font-size: 0.98rem;
            color: {palette['muted']};
            margin: 0;
            line-height: 1.5;
        }}
        .kpi-card {{
            background-color: {palette['surface']};
            border: 1px solid {palette['border']};
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
        }}
        .kpi-label {{
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {palette['muted']};
            font-weight: 600;
            margin-bottom: 0.25rem;
        }}
        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            color: {palette['text']};
            line-height: 1.2;
        }}
        .kpi-sub {{
            font-size: 0.8rem;
            color: {palette['accent']};
            margin-top: 0.25rem;
        }}
        .info-panel {{
            background-color: {palette['surface']};
            border: 1px solid {palette['border']};
            border-radius: 12px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 1rem;
        }}
        .tag-pill {{
            display: inline-block;
            background-color: {palette['surface_alt']};
            color: {palette['accent']};
            border: 1px solid {palette['border']};
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 500;
            margin: 0.2rem 0.25rem 0.2rem 0;
        }}
        .blog-preview-box {{
            background-color: {palette['surface']};
            border: 1px solid {palette['border']};
            border-radius: 12px;
            padding: 1.5rem 1.75rem;
            line-height: 1.7;
        }}
        .stButton > button, .stDownloadButton > button {{
            border-radius: 9px;
            font-weight: 600;
            padding: 0.5rem 1rem;
            transition: all 0.15s ease;
        }}
        h1, h2, h3, h4, p, li, label, .stMarkdown {{
            color: {palette['text']};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return palette


def render_kpi_card(label: str, value: str, subtext: str = "") -> None:
    """Render a styled dashboard KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def plot_bar_chart(
    labels: List[str],
    values: List[float],
    title: str,
    xlabel: str,
    palette: Dict[str, str],
    horizontal: bool = True,
) -> plt.Figure:
    """Build a crisp Matplotlib bar chart matching the active Dark/Light theme."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=130)
    fig.patch.set_facecolor(palette["chart_bg"])
    ax.set_facecolor(palette["chart_bg"])

    if horizontal:
        y_pos = list(range(len(labels)))
        bars = ax.barh(y_pos, values, color=palette["accent"], height=0.62, edgecolor="none")
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, color=palette["text"], fontsize=9)
        ax.invert_yaxis()
        ax.set_xlabel(xlabel, color=palette["muted"], fontsize=9)
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_width() + max(values, default=1) * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{val:g}",
                va="center",
                color=palette["text"],
                fontsize=8.5,
            )
    else:
        x_pos = list(range(len(labels)))
        bars = ax.bar(x_pos, values, color=palette["accent_2"], width=0.55)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(labels, color=palette["text"], fontsize=8.5, rotation=15, ha="right")
        ax.set_ylabel(xlabel, color=palette["muted"], fontsize=9)
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(values, default=1) * 0.02,
                f"{val:g}",
                ha="center",
                color=palette["text"],
                fontsize=8.5,
            )

    ax.set_title(title, color=palette["text"], fontsize=11, fontweight="bold", pad=10)
    ax.tick_params(colors=palette["muted"], labelsize=8.5)
    ax.grid(axis="x" if horizontal else "y", color=palette["grid"], linestyle="--", alpha=0.6)
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax.spines[spine].set_color(palette["border"])
    fig.tight_layout()
    return fig


def init_session_state() -> None:
    """Initialize persistent Streamlit session state keys."""
    defaults = {
        "nav_page": "Home Dashboard",
        "theme_mode": "Dark",
        "current_blog": None,
        "analyzer_input": None,
        "last_seo_result": None,
        "topic_input_val": "Artificial Intelligence",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def page_home(generator: BlogGenerator, palette: Dict[str, str]) -> None:
    """Page 1: Home Dashboard with KPIs, Matplotlib charts, and quick actions."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">DATA ALCOTT SYSTEMS &bull; TASK ID: AI-CM-001</div>
            <div class="hero-title">AI Blog Generator & SEO Intelligence Studio</div>
            <p class="hero-subtitle">
                Generate structured, SEO-optimized, readable blog articles powered by NLTK topic analysis,
                customizable templates &amp; tones, readability scoring, and real-time keyword analytics.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.2, 1.2, 2.6])
    with cta1:
        if st.button("Generate New Blog", type="primary", use_container_width=True):
            st.session_state["nav_page"] = "Generate Blog"
            st.rerun()
    with cta2:
        if st.button("Open SEO Analyzer", use_container_width=True):
            st.session_state["nav_page"] = "SEO Analyzer"
            st.rerun()

    history = generator.load_history()
    total_blogs = len(history)

    if total_blogs > 0:
        avg_seo = round(sum(float(b.get("seo_score", 0)) for b in history) / total_blogs, 1)
        avg_words = int(sum(int(b.get("stats", {}).get("word_count", 0)) for b in history) / total_blogs)
        avg_flesch = round(
            sum(float(b.get("stats", {}).get("readability", {}).get("flesch_reading_ease", 0)) for b in history)
            / total_blogs,
            1,
        )
    else:
        avg_seo, avg_words, avg_flesch = 0.0, 0, 0.0

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Generated Blogs", str(total_blogs), "Saved in JSON history")
    with k2:
        render_kpi_card("Average SEO Score", f"{avg_seo}/100" if total_blogs else "--", "On-page audit index")
    with k3:
        render_kpi_card("Avg. Word Count", str(avg_words) if total_blogs else "--", "Words per article")
    with k4:
        render_kpi_card("Avg. Readability", str(avg_flesch) if total_blogs else "--", "Flesch Reading Ease")

    if total_blogs == 0:
        st.info(
            "No saved blogs yet. Head over to **Generate Blog** to create your first SEO-optimized article, "
            "or try one of the quick sample topics!"
        )
        return

    c1, c2 = st.columns(2)
    with c1:
        template_counts: Dict[str, int] = {}
        for item in history:
            tpl = str(item.get("template", "Other"))
            template_counts[tpl] = template_counts.get(tpl, 0) + 1
        fig1 = plot_bar_chart(
            labels=list(template_counts.keys()),
            values=[float(v) for v in template_counts.values()],
            title="Generated Blogs by Template",
            xlabel="Article Count",
            palette=palette,
            horizontal=False,
        )
        st.pyplot(fig1, use_container_width=True)
        plt.close(fig1)

    with c2:
        recent = history[:6]
        labels = [str(b.get("topic", "Topic"))[:18] for b in recent]
        scores = [float(b.get("seo_score", 0)) for b in recent]
        fig2 = plot_bar_chart(
            labels=labels,
            values=scores,
            title="Recent Blog SEO Scores (0-100)",
            xlabel="SEO Score",
            palette=palette,
            horizontal=True,
        )
        st.pyplot(fig2, use_container_width=True)
        plt.close(fig2)

    st.subheader("Recent Generations")
    summary_rows = [
        {
            "Created": b.get("created_at", ""),
            "Topic": b.get("topic", ""),
            "Title": b.get("title", ""),
            "Template": b.get("template", ""),
            "Tone": b.get("tone", ""),
            "Words": b.get("stats", {}).get("word_count", 0),
            "SEO Score": f"{b.get('seo_score', 0)} ({b.get('seo_grade', '-')})",
            "Read Time": b.get("stats", {}).get("reading_time_label", ""),
        }
        for b in history[:10]
    ]
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)


def page_generate_blog(
    generator: BlogGenerator,
    nlp: NLPProcessor,
    seo: SEOOptimizer,
    palette: Dict[str, str],
) -> None:
    """Page 2: Generate Blog with Topic Analysis, Title Selection, Preview, and Export."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">CONTENT GENERATION WORKSPACE</div>
            <div class="hero-title">Generate SEO-Optimized Blog Post</div>
            <p class="hero-subtitle">
                Enter any topic, pick a structural template and tone, inspect NLTK-extracted keywords,
                and export publication-ready Markdown or Plain Text.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("Quick Sample Topics:")
    sample_topics = [
        "Artificial Intelligence",
        "Machine Learning",
        "Python Programming",
        "Digital Marketing",
        "Cybersecurity",
    ]
    pill_cols = st.columns(len(sample_topics))
    for idx, sample in enumerate(sample_topics):
        with pill_cols[idx]:
            if st.button(sample, key=f"sample_topic_{idx}", use_container_width=True):
                st.session_state["topic_input_val"] = sample
                st.rerun()

    templates_cfg = generator.config["templates"]  # type: ignore[index]
    tones_cfg = generator.config["tones"]  # type: ignore[index]
    template_names = generator.get_available_templates()
    tone_names = generator.get_available_tones()

    with st.form("blog_gen_form", clear_on_submit=False):
        col_left, col_right = st.columns([1.4, 1.0])
        with col_left:
            topic = st.text_input(
                "Blog Topic *",
                value=st.session_state["topic_input_val"],
                placeholder="e.g., Artificial Intelligence in Healthcare",
                help="Enter any subject or keyword phrase to analyze and turn into a structured blog.",
            )
            custom_kw_raw = st.text_input(
                "Custom Target Keywords (Optional, comma-separated)",
                placeholder="e.g., neural networks, automation, model deployment",
            )
        with col_right:
            template_name = st.selectbox("Blog Template", options=template_names, index=0)
            tone_name = st.selectbox("Writing Tone", options=tone_names, index=0)

        c_opt1, c_opt2 = st.columns(2)
        with c_opt1:
            st.caption(f"**Template Style:** {templates_cfg[template_name]['description']}")
        with c_opt2:
            st.caption(f"**Tone Profile:** {tones_cfg[tone_name]['description']}")

        auto_save = st.checkbox("Automatically save generated blog to JSON history & outputs/", value=True)
        submitted = st.form_submit_button("Analyze Topic & Generate Blog", type="primary", use_container_width=True)

    if submitted:
        st.session_state["topic_input_val"] = topic
        try:
            custom_kws = [k.strip() for k in custom_kw_raw.split(",") if k.strip()] if custom_kw_raw else None
            with st.spinner("Running NLTK topic analysis, generating structured sections, and scoring SEO..."):
                blog_record = generator.generate_blog(
                    topic=topic,
                    template_name=template_name,
                    tone=tone_name,
                    custom_keywords=custom_kws,
                )
                if auto_save:
                    generator.save_to_history(blog_record)
                    generator.save_output_files(blog_record, OUTPUTS_DIR)
            st.session_state["current_blog"] = blog_record
            st.success(f"Blog generated successfully using {blog_record['generation_engine']}!")
        except ValueError as exc:
            st.error(f"Input Error: {exc}")
        except Exception as exc:
            st.error(f"Unexpected error while generating blog: {exc}")

    blog = st.session_state.get("current_blog")
    if not blog:
        return

    st.divider()

    # Allow switching between generated SEO titles dynamically
    alt_titles: List[str] = list(blog.get("alternative_titles", [blog["title"]]))
    selected_title = st.selectbox(
        "Choose Your Preferred SEO Title (updates H1 & re-evaluates SEO)",
        options=alt_titles,
        index=alt_titles.index(blog["title"]) if blog["title"] in alt_titles else 0,
    )
    if selected_title != blog["title"]:
        updated_md = re.sub(r"^#\s+.+$", f"# {selected_title}", str(blog["markdown_content"]), count=1, flags=re.MULTILINE)
        seo_res = seo.evaluate_seo(
            title=selected_title,
            content=updated_md,
            topic=str(blog["topic"]),
            target_keywords=list(blog["keywords"]),
            meta_description=str(blog["meta_description"]),
        )
        blog["title"] = selected_title
        blog["markdown_content"] = updated_md
        blog["plain_text_content"] = generator.export_plain_text(updated_md)
        blog["seo_score"] = seo_res["seo_score"]
        blog["seo_grade"] = seo_res["grade"]
        blog["seo_checks"] = seo_res["checks"]
        blog["seo_recommendations"] = seo_res["recommendations"]
        blog["keyword_frequency"] = seo_res["keyword_table"].to_dict(orient="records")
        blog["stats"] = seo_res["stats"]
        st.session_state["current_blog"] = blog

    stats = blog["stats"]
    readability = stats["readability"]

    # Metrics row
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    with m1:
        render_kpi_card("SEO Score", f"{blog['seo_score']}/100", f"Grade {blog['seo_grade']}")
    with m2:
        render_kpi_card("Word Count", str(stats["word_count"]), stats["reading_time_label"])
    with m3:
        render_kpi_card("Sentences", str(stats["sentence_count"]), f"Avg {readability['avg_sentence_length']} w/sent")
    with m4:
        render_kpi_card("Paragraphs", str(stats["paragraph_count"]), f"H2: {stats['heading_counts']['h2']} | H3: {stats['heading_counts']['h3']}")
    with m5:
        render_kpi_card("Readability", str(readability["flesch_reading_ease"]), f"FK Grade {readability['flesch_kincaid_grade']}")
    with m6:
        render_kpi_card("Lexical Div.", f"{stats['lexical_diversity_pct']}%", f"{stats['unique_word_count']} unique")

    # Action bar
    a1, a2, a3, a4 = st.columns(4)
    slug = re.sub(r"[^a-z0-9]+", "_", str(blog["topic"]).lower()).strip("_") or "blog"
    with a1:
        st.download_button(
            "Download Markdown (.md)",
            data=str(blog["markdown_content"]),
            file_name=f"{slug}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with a2:
        st.download_button(
            "Download Plain Text (.txt)",
            data=str(blog["plain_text_content"]),
            file_name=f"{slug}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with a3:
        if st.button("Save to JSON History", use_container_width=True):
            generator.save_to_history(blog)
            paths = generator.save_output_files(blog, OUTPUTS_DIR)
            st.toast(f"Saved to JSON & {Path(paths['markdown_path']).name}")
    with a4:
        if st.button("Inspect in SEO Analyzer", use_container_width=True):
            st.session_state["analyzer_input"] = {
                "title": blog["title"],
                "topic": blog["topic"],
                "keywords": ", ".join(blog["keywords"]),
                "meta": blog["meta_description"],
                "content": blog["markdown_content"],
            }
            st.session_state["nav_page"] = "SEO Analyzer"
            st.rerun()

    tab_preview, tab_outline, tab_seo, tab_raw = st.tabs(
        ["Blog Preview", "Outline, Meta & Image Prompt", "SEO & Keyword Analytics", "Markdown Source"]
    )

    with tab_preview:
        st.markdown('<div class="blog-preview-box">', unsafe_allow_html=True)
        st.markdown(blog["markdown_content"])
        st.markdown("</div>", unsafe_allow_html=True)

    with tab_outline:
        col_o1, col_o2 = st.columns([1.1, 1.0])
        with col_o1:
            st.subheader("Topic Analysis & Extracted Keywords")
            st.write(f"**Detected Domain:** {blog['domain']}")
            st.write(f"**Search Intent:** {blog['search_intent']}")
            st.write(f"**Readability Level:** {readability['readability_label']}")
            kw_html = "".join(f'<span class="tag-pill">{kw}</span>' for kw in blog["keywords"])
            st.markdown(kw_html, unsafe_allow_html=True)

            st.subheader("Structured Outline")
            st.markdown(f"- **H1:** {blog['title']}")
            for sec in blog["outline"]:
                st.markdown(f"- **H2:** {sec['heading']}")
                for sub in sec.get("subsections", []):
                    st.markdown(f"  - **H3:** {sub}")

        with col_o2:
            st.subheader("Meta Description")
            st.info(blog["meta_description"])
            st.caption(f"Length: {len(str(blog['meta_description']))} characters (Target: 120–160)")

            st.subheader("SEO Tags")
            tags_html = "".join(f'<span class="tag-pill">#{t}</span>' for t in blog["seo_tags"])
            st.markdown(tags_html, unsafe_allow_html=True)

            st.subheader("AI Image Prompt (Hero Banner)")
            st.code(blog["image_prompt"], language="text")

    with tab_seo:
        col_s1, col_s2 = st.columns([1.1, 1.0])
        with col_s1:
            st.subheader("Target Keyword Frequency & Density")
            kw_df = pd.DataFrame(blog["keyword_frequency"])
            st.dataframe(kw_df, use_container_width=True, hide_index=True)

            st.subheader("On-Page SEO Audit")
            for chk in blog["seo_checks"]:
                icon = "✅" if chk["passed"] else "⚠️"
                st.markdown(f"{icon} **{chk['check']}** — {chk['detail']}")

            st.subheader("SEO Recommendations")
            for rec in blog["seo_recommendations"]:
                st.markdown(f"- {rec}")

        with col_s2:
            top_words = stats.get("top_keywords", [])[:10]
            if top_words:
                fig_kw = plot_bar_chart(
                    labels=[w for w, _ in top_words],
                    values=[float(c) for _, c in top_words],
                    title="Top Content Keywords (NLTK FreqDist)",
                    xlabel="Occurrences",
                    palette=palette,
                    horizontal=True,
                )
                st.pyplot(fig_kw, use_container_width=True)
                plt.close(fig_kw)

    with tab_raw:
        st.code(blog["markdown_content"], language="markdown")


def page_seo_analyzer(
    generator: BlogGenerator,
    nlp: NLPProcessor,
    analyzer: ContentAnalyzer,
    seo: SEOOptimizer,
    palette: Dict[str, str],
) -> None:
    """Page 3: Standalone & Integrated SEO + NLTK Readability Analyzer."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">NLP &amp; ON-PAGE SEO DIAGNOSTICS</div>
            <div class="hero-title">SEO &amp; Readability Analyzer</div>
            <p class="hero-subtitle">
                Evaluate any blog draft or saved article using NLTK tokenization, Flesch readability scoring,
                keyword density calculation, and automated SEO recommendations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = generator.load_history()
    if history:
        with st.expander("Load a Saved Blog from History"):
            options = {f"{b['title']} ({b['topic']})": b for b in history}
            chosen = st.selectbox("Select Saved Article", list(options.keys()))
            if st.button("Load Selected Article into Editor"):
                sel = options[chosen]
                st.session_state["analyzer_input"] = {
                    "title": sel["title"],
                    "topic": sel["topic"],
                    "keywords": ", ".join(sel.get("keywords", [])),
                    "meta": sel.get("meta_description", ""),
                    "content": sel["markdown_content"],
                }
                st.rerun()

    prefill = st.session_state.get("analyzer_input") or {
        "title": "How Artificial Intelligence Is Reshaping Modern Workflows",
        "topic": "Artificial Intelligence",
        "keywords": "artificial intelligence, automation, machine learning, data modeling, scalability",
        "meta": "Explore how Artificial Intelligence improves automation, data modeling, and scalability in modern workflows.",
        "content": (
            "# How Artificial Intelligence Is Reshaping Modern Workflows\n\n"
            "Artificial intelligence has moved rapidly from research labs into everyday business systems. "
            "Organizations adopt automation and machine learning to accelerate decisions and improve consistency.\n\n"
            "## Core Capabilities\n\n"
            "### Data Modeling and Prediction\n\n"
            "Modern artificial intelligence pipelines rely on clean training data, careful feature engineering, "
            "and continuous monitoring.\n\n"
            "- Automate repetitive document review and routing.\n"
            "- Improve forecasting accuracy with historical trend analysis.\n"
            "- Maintain clear human oversight for high-impact decisions.\n\n"
            "## Practical Next Steps\n\n"
            "Start with a focused pilot where scalability and measurable outcomes can be verified cleanly."
        ),
    }

    title_val = st.text_input("Article Title (H1)", value=prefill["title"])
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        topic_val = st.text_input("Primary Topic", value=prefill["topic"])
    with col_a2:
        kw_val = st.text_input("Target Keywords (comma-separated)", value=prefill["keywords"])

    meta_val = st.text_area(
        "Meta Description",
        value=prefill["meta"],
        height=75,
        help="Ideal length is 120–160 characters.",
    )
    st.caption(f"Meta description character count: {len(meta_val.strip())}/160")

    content_val = st.text_area("Blog Content (Markdown or Plain Text)", value=prefill["content"], height=260)

    b1, b2, b3 = st.columns([1.4, 1.2, 1.2])
    run_audit = b1.button("Run SEO & NLP Audit", type="primary", use_container_width=True)
    gen_meta = b2.button("Auto-Generate Meta Description", use_container_width=True)
    extract_kw = b3.button("Extract Keywords with NLTK", use_container_width=True)

    if gen_meta:
        kws = [k.strip() for k in kw_val.split(",") if k.strip()] or [topic_val]
        new_meta = seo.generate_meta_description(topic_val or "your topic", kws)
        st.session_state["analyzer_input"] = {
            "title": title_val,
            "topic": topic_val,
            "keywords": kw_val,
            "meta": new_meta,
            "content": content_val,
        }
        st.rerun()

    if extract_kw:
        extracted = [w for w, _ in nlp.extract_keywords(content_val, top_n=8)]
        if extracted:
            st.session_state["analyzer_input"] = {
                "title": title_val,
                "topic": topic_val,
                "keywords": ", ".join(extracted),
                "meta": meta_val,
                "content": content_val,
            }
            st.rerun()
        else:
            st.warning("Not enough text to extract keywords.")

    if run_audit or st.session_state.get("last_seo_result") is None:
        try:
            target_kws = [k.strip() for k in kw_val.split(",") if k.strip()]
            if not target_kws:
                target_kws = [w for w, _ in nlp.extract_keywords(content_val, top_n=6)] or [topic_val]
            result = seo.evaluate_seo(
                title=title_val,
                content=content_val,
                topic=topic_val or title_val,
                target_keywords=target_kws,
                meta_description=meta_val,
            )
            st.session_state["last_seo_result"] = result
        except ValueError as exc:
            st.error(f"Validation Error: {exc}")
            return

    res = st.session_state["last_seo_result"]
    stats = res["stats"]
    readability = stats["readability"]

    st.divider()
    r1, r2, r3, r4, r5 = st.columns(5)
    with r1:
        render_kpi_card("SEO Score", f"{res['seo_score']}/100", f"Grade {res['grade']}")
    with r2:
        render_kpi_card("Word Count", str(stats["word_count"]), stats["reading_time_label"])
    with r3:
        render_kpi_card("Sentences", str(stats["sentence_count"]), f"{stats['paragraph_count']} paragraphs")
    with r4:
        render_kpi_card("Flesch Ease", str(readability["flesch_reading_ease"]), str(readability["readability_label"]))
    with r5:
        render_kpi_card("FK Grade", str(readability["flesch_kincaid_grade"]), f"Avg {readability['avg_syllables_per_word']} syl/word")

    c_left, c_right = st.columns([1.05, 1.0])
    with c_left:
        st.subheader("Target Keyword Density")
        kw_df: pd.DataFrame = res["keyword_table"]
        st.dataframe(kw_df, use_container_width=True, hide_index=True)

        st.subheader("SEO Audit Checklist")
        for chk in res["checks"]:
            icon = "✅" if chk["passed"] else "⚠️"
            st.markdown(f"{icon} **{chk['check']}** — {chk['detail']}")

        st.subheader("Actionable Recommendations")
        for rec in res["recommendations"]:
            st.markdown(f"- {rec}")

    with c_right:
        freq_df = analyzer.frequency_dataframe(content_val, top_n=10)
        if not freq_df.empty:
            fig_freq = plot_bar_chart(
                labels=freq_df["Keyword"].tolist(),
                values=[float(x) for x in freq_df["Frequency"].tolist()],
                title="Top Non-Stopword Terms (NLTK FreqDist)",
                xlabel="Frequency",
                palette=palette,
                horizontal=True,
            )
            st.pyplot(fig_freq, use_container_width=True)
            plt.close(fig_freq)

        if not kw_df.empty:
            fig_den = plot_bar_chart(
                labels=kw_df["Keyword"].tolist()[:8],
                values=[float(x) for x in kw_df["Density (%)"].tolist()[:8]],
                title="Target Keyword Density (%)",
                xlabel="Density (%)",
                palette=palette,
                horizontal=False,
            )
            st.pyplot(fig_den, use_container_width=True)
            plt.close(fig_den)


def page_history(generator: BlogGenerator) -> None:
    """Page 4: Blog History browser, search/filter, preview, export, and delete."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">JSON REPOSITORY &amp; ARCHIVE</div>
            <div class="hero-title">Blog Generation History</div>
            <p class="hero-subtitle">
                Browse, filter, preview, export, or manage all blog posts persisted in
                <code>data/generated_blogs.json</code>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = generator.load_history()
    if not history:
        st.info("Your blog history is currently empty. Generate a blog first to see it saved here.")
        return

    f1, f2, f3, f4 = st.columns([1.6, 1.0, 1.0, 1.0])
    with f1:
        search_q = st.text_input("Search by topic or title", placeholder="Filter blogs...")
    with f2:
        tpl_filter = st.selectbox("Template", ["All"] + generator.get_available_templates())
    with f3:
        tone_filter = st.selectbox("Tone", ["All"] + generator.get_available_tones())
    with f4:
        min_score = st.slider("Min SEO Score", min_value=0, max_value=100, value=0)

    filtered = []
    for item in history:
        text_haystack = f"{item.get('topic', '')} {item.get('title', '')}".lower()
        if search_q.strip() and search_q.strip().lower() not in text_haystack:
            continue
        if tpl_filter != "All" and item.get("template") != tpl_filter:
            continue
        if tone_filter != "All" and item.get("tone") != tone_filter:
            continue
        if float(item.get("seo_score", 0)) < min_score:
            continue
        filtered.append(item)

    col_top_l, col_top_r = st.columns([3, 1])
    with col_top_l:
        st.write(f"Showing **{len(filtered)}** of **{len(history)}** saved blogs.")
    with col_top_r:
        st.download_button(
            "Export All History (.json)",
            data=json.dumps(history, indent=2, ensure_ascii=False),
            file_name="generated_blogs_history.json",
            mime="application/json",
            use_container_width=True,
        )

    if not filtered:
        st.warning("No blogs match the current filter criteria.")
        return

    table_rows = [
        {
            "ID": b["id"],
            "Created": b["created_at"],
            "Topic": b["topic"],
            "Title": b["title"],
            "Template": b["template"],
            "Tone": b["tone"],
            "Words": b.get("stats", {}).get("word_count", 0),
            "SEO Score": b.get("seo_score", 0),
        }
        for b in filtered
    ]
    st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

    st.divider()
    label_map = {f"[{b['created_at']}] {b['title']} (ID: {b['id']})": b for b in filtered}
    selected_label = st.selectbox("Inspect Saved Blog", options=list(label_map.keys()))
    selected_blog = label_map[selected_label]

    act1, act2, act3, act4 = st.columns(4)
    slug = re.sub(r"[^a-z0-9]+", "_", str(selected_blog["topic"]).lower()).strip("_") or "blog"
    with act1:
        st.download_button(
            "Download Markdown (.md)",
            data=str(selected_blog["markdown_content"]),
            file_name=f"{slug}_{selected_blog['id']}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with act2:
        st.download_button(
            "Download Text (.txt)",
            data=str(selected_blog["plain_text_content"]),
            file_name=f"{slug}_{selected_blog['id']}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with act3:
        if st.button("Open in SEO Analyzer", key=f"open_seo_{selected_blog['id']}", use_container_width=True):
            st.session_state["analyzer_input"] = {
                "title": selected_blog["title"],
                "topic": selected_blog["topic"],
                "keywords": ", ".join(selected_blog.get("keywords", [])),
                "meta": selected_blog.get("meta_description", ""),
                "content": selected_blog["markdown_content"],
            }
            st.session_state["nav_page"] = "SEO Analyzer"
            st.rerun()
    with act4:
        if st.button("Delete Blog", key=f"del_{selected_blog['id']}", use_container_width=True):
            generator.delete_from_history(str(selected_blog["id"]))
            st.success(f"Deleted blog '{selected_blog['title']}'.")
            st.rerun()

    st.markdown(f"**Meta Description:** {selected_blog.get('meta_description', '')}")
    st.markdown(f"**Image Prompt:** `{selected_blog.get('image_prompt', '')}`")
    st.markdown('<div class="blog-preview-box">', unsafe_allow_html=True)
    st.markdown(selected_blog["markdown_content"])
    st.markdown("</div>", unsafe_allow_html=True)


def page_about(nlp: NLPProcessor) -> None:
    """Page 5: About Project, Architecture, Internship Metadata, and Tech Stack."""
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">INTERNSHIP DELIVERABLE DOCUMENTATION</div>
            <div class="hero-title">About AI Blog Generator</div>
            <p class="hero-subtitle">
                Built for the Data Alcott Systems Generative AI &amp; Content Creation Internship.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            <div class="info-panel">
                <h3>Internship Information</h3>
                <ul>
                    <li><strong>Project Name:</strong> AI Blog Generator</li>
                    <li><strong>Company:</strong> Data Alcott Systems</li>
                    <li><strong>Task ID:</strong> AI-CM-001</li>
                    <li><strong>Domain:</strong> Content Creation &amp; Marketing &ndash; Generative AI</li>
                    <li><strong>Student Code:</strong> DAS015038</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="info-panel">
                <h3>Technology Stack</h3>
                <ul>
                    <li><strong>Frontend:</strong> Streamlit (Dark/Light Dashboard UI)</li>
                    <li><strong>NLP Engine:</strong> NLTK (Tokenization, Stopwords, FreqDist, Readability)</li>
                    <li><strong>Data &amp; Charts:</strong> Pandas &amp; Matplotlib</li>
                    <li><strong>Storage:</strong> JSON (<code>templates.json</code>, <code>generated_blogs.json</code>)</li>
                    <li><strong>NLTK Corpora Active:</strong> Punkt={nlp._punkt_available}, Stopwords={nlp._stopwords_available}</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("System Architecture Pipeline")
    st.markdown(
        """
        1. **Topic Analysis (`src/nlp_processor.py`)**: Validates the topic, tokenizes terms with NLTK, removes stopwords, classifies the content domain, and extracts core + semantic keywords.
        2. **Structured Generation (`src/blog_generator.py`)**: Combines `data/templates.json` (`How-to Guide`, `Listicle`, `Comparison`, `Informational`) with tone profiles (`Professional`, `Friendly`, `Educational`, `Conversational`)—and optionally supports OpenAI/Gemini APIs when configured—to produce clean H1/H2/H3 Markdown articles.
        3. **Content Statistics (`src/content_analyzer.py`)**: Computes word count, sentence count, paragraph count, reading time, lexical diversity, Flesch Reading Ease, and Flesch-Kincaid Grade Level.
        4. **SEO Optimization (`src/seo_optimizer.py`)**: Scores on-page SEO (0–100), generates meta descriptions, SEO tags, hero image prompts, keyword density DataFrames, and actionable SEO recommendations.
        """
    )


# ---------------------------------------------------------------------------
# Application Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    init_session_state()
    engines = get_engines()
    nlp: NLPProcessor = engines["nlp"]  # type: ignore[assignment]
    analyzer: ContentAnalyzer = engines["analyzer"]  # type: ignore[assignment]
    seo: SEOOptimizer = engines["seo"]  # type: ignore[assignment]
    generator: BlogGenerator = engines["generator"]  # type: ignore[assignment]

    with st.sidebar:
        st.markdown("## ✍️ AI Blog Generator")
        st.caption("Data Alcott Systems | Task `AI-CM-001`")
        st.caption("Student Code: `DAS015038`")
        st.divider()

        theme_choice = st.radio(
            "Theme Mode",
            options=["Dark", "Light"],
            index=0 if st.session_state["theme_mode"] == "Dark" else 1,
            horizontal=True,
        )
        st.session_state["theme_mode"] = theme_choice

        nav_options = [
            "Home Dashboard",
            "Generate Blog",
            "SEO Analyzer",
            "Blog History",
            "About Project",
        ]
        selected_page = st.radio(
            "Navigation",
            options=nav_options,
            index=nav_options.index(st.session_state["nav_page"]),
        )
        st.session_state["nav_page"] = selected_page

        st.divider()
        history_count = len(generator.load_history())
        st.metric("Saved Blogs", history_count)
        st.caption(
            f"NLP Engine: NLTK (`punkt`: {'On' if nlp._punkt_available else 'Fallback'}, "
            f"`stopwords`: {'On' if nlp._stopwords_available else 'Fallback'})"
        )

    palette = apply_theme(st.session_state["theme_mode"])

    page = st.session_state["nav_page"]
    if page == "Home Dashboard":
        page_home(generator, palette)
    elif page == "Generate Blog":
        page_generate_blog(generator, nlp, seo, palette)
    elif page == "SEO Analyzer":
        page_seo_analyzer(generator, nlp, analyzer, seo, palette)
    elif page == "Blog History":
        page_history(generator)
    elif page == "About Project":
        page_about(nlp)


if __name__ == "__main__":
    main()
