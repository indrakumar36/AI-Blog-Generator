# AI Blog Generator

An intelligent, SEO-optimized **AI Blog Generator** built for the **Data Alcott Systems** Generative AI & Content Creation Internship. The application accepts any topic, analyzes it using **NLTK**, extracts target keywords, generates attractive SEO titles and structured outlines, composes complete Markdown blog posts across multiple templates and tones, evaluates on-page SEO metrics, and visualizes content analytics in a modern Dark/Light **Streamlit** dashboard.

---

## Internship Information

| Field | Details |
| :--- | :--- |
| **Project Name** | AI Blog Generator |
| **Company** | Data Alcott Systems |
| **Internship Task ID** | AI-CM-001 |
| **Domain** | Content Creation & Marketing – Generative AI |
| **Student Code** | DAS015038 |

---

## Core & Advanced Features

### Core Features
1. **Topic Analysis (`NLTK`)**: Validates topics, tokenizes terms, removes stopwords, classifies the content domain, infers search intent, and extracts target keywords.
2. **SEO Title Generator**: Produces 5 compelling, SERP-friendly title variations with natural keyword placement.
3. **Blog Outline Generator**: Builds structured H1, H2, and H3 hierarchies tailored to the selected blog format.
4. **Blog Content Generator**: Creates complete, non-repetitive articles (introduction, structured body sections with bullet points, and conclusion). Works **100% offline without any API key**, with optional OpenAI/Gemini API enhancement when configured via environment variables (`OPENAI_API_KEY` or `GEMINI_API_KEY`).
5. **SEO Optimization**: Generates meta descriptions (120–160 chars), SEO tags, keyword frequency & density tables (`Pandas`), an overall 0–100 SEO score, and actionable SEO recommendations.
6. **Clean Formatting**: Outputs properly structured H1/H2/H3 Markdown and clean plain text.

### Advanced Features
- **4 Blog Templates**: `How-to Guide`, `Listicle`, `Comparison`, `Informational`
- **4 Writing Tones**: `Professional`, `Friendly`, `Educational`, `Conversational`
- **Readability & Content Metrics**: Flesch Reading Ease, Flesch-Kincaid Grade Level, word count, sentence count, paragraph count, lexical diversity, and estimated reading time (200 WPM)
- **Hero Image Prompt Generator**: Ready-to-use visual prompt tailored to topic, template, and tone
- **Multi-Format Export & Persistence**: Download as Markdown (`.md`) and Plain Text (`.txt`), save to `outputs/`, and persist blog history in `data/generated_blogs.json` (no database required)
- **5-Page Dark/Light Dashboard**: `Home Dashboard`, `Generate Blog`, `SEO Analyzer`, `Blog History`, and `About Project` with interactive Matplotlib charts

---

## Technologies Used

- **Python 3.10+**
- **Streamlit** (multi-page web frontend & Dark/Light UI)
- **NLTK** (sentence/word tokenization, stopword removal, `FreqDist` keyword extraction, readability analysis)
- **Pandas** (tabular analytics & keyword density DataFrames)
- **Matplotlib** (themed frequency, template distribution, and SEO score charts)
- **JSON** (template configuration & persistent blog history)
- **ReportLab** (internship project report PDF generation)

---

## Project Structure

```text
AI_Blog_Generator/
│
├── app.py                      # Main 5-page Streamlit web application
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── .gitignore                  # Git ignore rules
│
├── src/
│   ├── __init__.py
│   ├── blog_generator.py       # Template/tone blog generation, exports & JSON history
│   ├── seo_optimizer.py        # SEO scoring (0-100), keyword density, meta & tags
│   ├── nlp_processor.py        # NLTK tokenization, stopwords, FreqDist & readability
│   └── content_analyzer.py     # Word, sentence, paragraph & reading-time analytics
│
├── data/
│   ├── templates.json          # Blog templates & tone profiles
│   └── generated_blogs.json    # Saved blog generation history
│
├── docs/
│   ├── PROJECT_REPORT.md       # 1-2 page internship project report (Markdown)
│   ├── PROJECT_REPORT.pdf      # Formatted PDF internship report
│   ├── generate_report_pdf.py  # Script to regenerate the PDF report
│   └── DEMO_VIDEO_GUIDE.md     # Step-by-step demo video recording instructions
│
├── tests/
│   ├── test_pipeline.py        # Unit test suite
│   └── smoke_test.py           # Quick core-module smoke test across 5 topics
│
├── outputs/                    # Exported .md and .txt blog files
└── screenshots/                # Application screenshots for evaluation
```

---

## Installation & Setup

### 1. Clone or Navigate to the Project Folder
```bash
cd AI_Blog_Generator
```

### 2. Create a Virtual Environment (Recommended)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. (Optional) Pre-Download NLTK Corpora
The application runs out of the box using built-in NLTK tokenizers (`PunktSentenceTokenizer`, `TreebankWordTokenizer`) even offline. If you have internet access and also want pickled NLTK corpora installed locally:
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"
```

---

## How to Run the Application

Start the Streamlit dashboard from inside the `AI_Blog_Generator/` directory:
```bash
streamlit run app.py
```
Then open the local URL printed in your terminal (typically `http://localhost:8501`).

### Quick Core Smoke Test
```bash
python tests/smoke_test.py
```

---

## Example Output Summary

Verified output across the 5 internship evaluation topics:

| Topic | Template | Tone | Word Count | Flesch Ease | SEO Score |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Cybersecurity** | How-to Guide | Professional | 634 | 49.29 | 100/100 (A+) |
| **Machine Learning** | How-to Guide | Educational | 626 | 60.27 | 90/100 (A+) |
| **Python Programming** | Listicle | Friendly | 526 | 53.21 | 82/100 (A) |
| **Digital Marketing** | Comparison | Conversational | 514 | 51.09 | 82/100 (A) |
| **Artificial Intelligence** | Informational | Professional | 415 | 33.14 | 78/100 (B) |

### Sample Generated Snippet (`Cybersecurity` — How-to Guide / Professional)
```markdown
# How to Master Cybersecurity: A Practical Step-by-Step Guide

Organizations across industries are increasingly prioritizing Cybersecurity to strengthen
operational resilience and deliver measurable impact. In this how-to guide article, we break
down the core pillars of **Cybersecurity**—including threat detection, risk mitigation, and
clear steps you can apply right away.

## Why Cybersecurity Matters Right Now
...
```

---

## Screenshots

| Page | Screenshot |
| :--- | :--- |
| **Home Dashboard** | ![Home Dashboard](screenshots/01_home_dashboard.png) |
| **Generate Blog** | ![Generate Blog](screenshots/02_generate_blog.png) |
| **SEO Analyzer** | ![SEO Analyzer](screenshots/03_seo_analyzer.png) |
| **Blog History** | ![Blog History](screenshots/04_blog_history.png) |
| **About Project** | ![About Project](screenshots/05_about_project.png) |

---

## Deliverables & Documentation

- **Project Report:** [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md) | [docs/PROJECT_REPORT.pdf](docs/PROJECT_REPORT.pdf)
- **Demo Video Recording Guide:** [docs/DEMO_VIDEO_GUIDE.md](docs/DEMO_VIDEO_GUIDE.md)
