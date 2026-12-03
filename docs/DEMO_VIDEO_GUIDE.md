# Demo Video Recording Guide – AI Blog Generator

**Task ID:** AI-CM-001 | **Student Code:** DAS015038 | **Company:** Data Alcott Systems

Use this step-by-step script (3–4 minutes total) to record a clear, polished walkthrough video for internship submission.

---

## 1. Pre-Recording Checklist
1. Open a terminal inside `AI_Blog_Generator/` and launch the application:
   ```bash
   streamlit run app.py
   ```
2. Set your browser window to **1920x1080** (or **1280x720** zoomed to 100%) and close unrelated tabs.
3. Confirm your microphone levels are clear and free of background noise.

---

## 2. Recommended Walkthrough Script (3–4 Minutes)

### Scene 1: Introduction & Home Dashboard (0:00 – 0:45)
- **On Screen:** `Home Dashboard` in Dark Theme.
- **Narration:** Introduce yourself with Student Code `DAS015038`, Data Alcott Systems Task `AI-CM-001`, and the goal of the **AI Blog Generator**.
- **Action:** Point out the KPI summary cards, Matplotlib charts (blogs by template & SEO scores), and toggle between **Dark** and **Light** mode in the sidebar.

### Scene 2: Generating a Blog Post (0:45 – 2:00)
- **On Screen:** Click `Generate Blog` in the sidebar.
- **Action:**
  1. Select or type a topic (e.g., `Machine Learning` or `Cybersecurity`).
  2. Choose a template (`How-to Guide`) and tone (`Educational`).
  3. Click **Analyze Topic & Generate Blog**.
  4. Switch between the generated SEO title options in the dropdown to show live H1 + SEO re-scoring.
  5. Walk through the tabs: **Blog Preview**, **Outline, Meta & Image Prompt**, **SEO & Keyword Analytics**, and **Markdown Source**.
  6. Click **Download Markdown (.md)** and **Download Plain Text (.txt)**.

### Scene 3: SEO & Readability Analyzer (2:00 – 2:45)
- **On Screen:** Click **Inspect in SEO Analyzer** (or navigate via sidebar).
- **Action:** Show the Flesch Reading Ease score, Flesch-Kincaid Grade Level, keyword density DataFrame, Matplotlib charts, and actionable SEO recommendations. Click **Auto-Generate Meta Description** or **Extract Keywords with NLTK** to demonstrate live NLP interaction.

### Scene 4: Blog History & About Project (2:45 – 3:30)
- **On Screen:** Navigate to `Blog History`, then `About Project`.
- **Action:** Filter saved blogs by template/tone/SEO score, preview an archived blog from `data/generated_blogs.json`, and conclude on `About Project` summarizing the modular `src/` architecture.

---

## 3. Recommended Recording Tools
- **Windows:** OBS Studio (1080p MP4, 30 FPS) or Xbox Game Bar (`Win + G`).
- **Browser/Cross-Platform:** Loom or Screenity.
- **Output Format:** Export as `AI_Blog_Generator_Demo_DAS015038.mp4`.
