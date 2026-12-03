# Project Report: AI Blog Generator

**Organization:** Data Alcott Systems  
**Internship Task ID:** AI-CM-001  
**Domain:** Content Creation & Marketing – Generative AI  
**Student Code:** DAS015038  

---

## 1. Executive Summary
The **AI Blog Generator** is a complete Python and Natural Language Processing (NLP) web application built with **Streamlit**, **NLTK**, **Pandas**, and **Matplotlib**. Designed to run reliably without requiring an external database or paid API key (while supporting optional OpenAI/Gemini API enhancement), the platform enables content creators and marketers to convert any topic into a structured, SEO-optimized, readable Markdown blog post.

## 2. Objectives & Scope
- **Automated Topic Analysis:** Tokenize user topics, remove stopwords, classify the domain, infer search intent, and extract target keywords using NLTK.
- **Multi-Template & Multi-Tone Generation:** Support four structural templates (`How-to Guide`, `Listicle`, `Comparison`, `Informational`) and four tones (`Professional`, `Friendly`, `Educational`, `Conversational`) stored cleanly in `data/templates.json`.
- **On-Page SEO & Readability Diagnostics:** Compute Flesch Reading Ease, Flesch-Kincaid Grade Level, keyword frequency/density tables, meta descriptions, SEO tags, hero image prompts, and a transparent 0–100 SEO score with actionable recommendations.
- **Interactive Dashboard & Persistence:** Deliver a 5-page Streamlit interface with Dark/Light themes, Matplotlib analytics, JSON history (`data/generated_blogs.json`), and `.md`/`.txt` exports.

## 3. System Architecture
The codebase follows a modular `src/` package layout:

| Module | Responsibility |
| :--- | :--- |
| `src/nlp_processor.py` | NLTK sentence/word tokenization (`PunktSentenceTokenizer`, `TreebankWordTokenizer`, `sent_tokenize`, `word_tokenize`), stopword removal, `FreqDist` keyword extraction, syllable counting, and Flesch readability analysis. |
| `src/blog_generator.py` | Loads JSON templates/tones, generates 5 SEO titles, creates H1/H2/H3 outlines, composes non-repetitive domain-aware sections, exports `.md`/`.txt`, and manages JSON blog history. |
| `src/content_analyzer.py` | Computes word, sentence, paragraph, and heading counts, estimated reading time (200 WPM), lexical diversity, and Pandas frequency DataFrames. |
| `src/seo_optimizer.py` | Evaluates 6 on-page SEO checks (title length/keyword, depth, headings, keyword density, meta description, readability/lists) into a 0–100 score and generates meta descriptions, SEO tags, and image prompts. |
| `app.py` | 5-page Streamlit dashboard (`Home Dashboard`, `Generate Blog`, `SEO Analyzer`, `Blog History`, `About Project`) with Dark/Light theme switching and Matplotlib charts. |

## 4. Verification Results (5 Internship Topics)
Core module smoke testing verified input validation, standalone SEO auditing, and end-to-end generation across all five required domains:

| Topic | Template | Tone | Words | Flesch Ease | SEO Score |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Cybersecurity** | How-to Guide | Professional | 634 | 49.29 | 100/100 (A+) |
| **Machine Learning** | How-to Guide | Educational | 626 | 60.27 | 90/100 (A+) |
| **Python Programming** | Listicle | Friendly | 526 | 53.21 | 82/100 (A) |
| **Digital Marketing** | Comparison | Conversational | 514 | 51.09 | 82/100 (A) |
| **Artificial Intelligence** | Informational | Professional | 415 | 33.14 | 78/100 (B) |

## 5. Conclusion & Future Enhancements
The project meets all functional, UI/UX, NLP, and documentation deliverables for Task `AI-CM-001` without database overhead. Future enhancements include multi-language stopword/readability support, direct CMS publishing connectors (WordPress/Ghost), and automated SERP competitor benchmarking.
