# Offline AI Resume & Job Description Matcher

An offline NLP web application built with Python and Streamlit that parses PDF resumes, calculates ATS skill alignment and TF-IDF cosine similarity against any job description, and generates downloadable PDF and Markdown feedback reports—with zero paid API keys required.

## Features
- **PDF Resume Extraction:** Parses text from multi-page PDF resumes using `pypdf`.
- **Hybrid ATS Scoring:** Combines weighted technical skill matching (60%) with custom TF-IDF + cosine similarity scoring (40%).
- **Actionable Feedback:** Detects missing JD skills, high-frequency keywords, weak action verbs, and unquantified bullets.
- **One-Click Exports:** Generates clean feedback reports in both `.pdf` (`fpdf2`) and `.md` formats.
- **Unit Tested:** Includes automated assertion tests in `test_analyzer.py`.

## Tech Stack
- **Language:** Python 3
- **Frontend:** Streamlit
- **PDF & Reporting:** `pypdf`, `fpdf2`
- **NLP Engine:** Pure-Python TF-IDF Vectorizer & Cosine Similarity

## How to Run Locally
1. Clone the repository:
   ```bash
   git clone https://github.com<your-username>/offline-resume-jd-matcher.git
   cd offline-resume-jd-matcher
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows (Git Bash):
   source .venv/Scripts/activate
   ```
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run unit tests and launch the app:
   ```bash
   python test_analyzer.py
   python -m streamlit run app.py
   ```
