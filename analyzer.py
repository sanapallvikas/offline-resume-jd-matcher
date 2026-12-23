import re
import math
from collections import Counter
from datetime import datetime
from pypdf import PdfReader
from fpdf import FPDF

TECH_SKILLS = {
    "c++", "c", "java", "python", "sql", "javascript", "typescript", "react",
    "node.js", "fastapi", "flask", "django", "html", "css", "git", "github",
    "docker", "aws", "azure", "gcp", "linux", "oop", "oops", "dsa",
    "data structures", "algorithms", "dbms", "operating systems", "computer networks",
    "machine learning", "deep learning", "nlp", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "generative ai", "llm", "rag", "rest api", "mongodb",
    "mysql", "postgresql", "testing", "deployment", "architecture", "agile"
}

ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "engineered", "optimized",
    "automated", "deployed", "tested", "reduced", "improved", "created", "architected"
}

STOP_WORDS = {
    "the", "and", "to", "of", "in", "a", "for", "with", "on", "is", "as", "are",
    "at", "be", "this", "that", "from", "or", "an", "by", "will", "we", "you", "your"
}

def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def _tokenize(text: str) -> list[str]:
    words = [w for w in clean_text(text).split() if w not in STOP_WORDS and len(w) > 1]
    bigrams = [f"{words[i]} {words[i+1]}" for i in range(len(words) - 1)]
    return words + bigrams

def compute_similarity(resume_text: str, jd_text: str) -> float:
    res_tokens = _tokenize(resume_text)
    jd_tokens = _tokenize(jd_text)
    if not res_tokens or not jd_tokens:
        return 0.0

    res_counts = Counter(res_tokens)
    jd_counts = Counter(jd_tokens)
    vocab = set(res_counts.keys()) | set(jd_counts.keys())

    dot = 0.0
    norm_res = 0.0
    norm_jd = 0.0

    for term in vocab:
        df = (1 if term in res_counts else 0) + (1 if term in jd_counts else 0)
        idf = math.log((2 + 1) / (df + 1)) + 1.0
        w_res = (res_counts[term] / len(res_tokens)) * idf
        w_jd = (jd_counts[term] / len(jd_tokens)) * idf
        dot += w_res * w_jd
        norm_res += w_res * w_res
        norm_jd += w_jd * w_jd

    if norm_res == 0 or norm_jd == 0:
        return 0.0
    score = dot / (math.sqrt(norm_res) * math.sqrt(norm_jd))
    return round(float(score) * 100, 1)

def analyze_skills(resume_text: str, jd_text: str) -> tuple[list[str], list[str]]:
    res_clean = f" {clean_text(resume_text)} "
    jd_clean = f" {clean_text(jd_text)} "
    jd_skills = {skill for skill in TECH_SKILLS if f" {skill} " in jd_clean}
    matched = sorted([s for s in jd_skills if f" {s} " in res_clean])
    missing = sorted([s for s in jd_skills if f" {s} " not in res_clean])
    return matched, missing

def get_top_missing_keywords(resume_text: str, jd_text: str, top_n: int = 8) -> list[str]:
    jd_words = [w for w in clean_text(jd_text).split() if w not in STOP_WORDS and len(w) > 2]
    top_jd = [word for word, _ in Counter(jd_words).most_common(30)]
    res_clean = clean_text(resume_text)
    missing = [kw for kw in top_jd if kw not in res_clean]
    return missing[:top_n]

def generate_offline_recommendations(resume_text: str, matched: list[str], missing: list[str]) -> list[str]:
    tips = []
    res_clean = clean_text(resume_text)
    if missing:
        top_missing = ", ".join(missing[:5])
        tips.append(f"Add Missing JD Skills: Incorporate {top_missing} into your Skills or Project bullets.")
    used_verbs = [v for v in ACTION_VERBS if f" {v} " in f" {res_clean} "]
    if len(used_verbs) < 4:
        tips.append("Use Stronger Action Verbs: Start bullets with Engineered, Optimized, Implemented, or Tested.")
    if not re.search(r"\d+(%|\+|x|ms|s)?", resume_text):
        tips.append("Quantify Your Impact: Add measurable numbers (e.g., Solved 150+ DSA problems).")
    if len(resume_text.split()) > 650:
        tips.append("Trim Word Count: Keep your resume under 650 words so it fits cleanly on 1 page.")
    if not tips:
        tips.append("Strong Alignment: Your resume includes key technical terms, action verbs, and metrics!")
    return tips

def build_markdown_report(overall_score: float, skill_match_pct: float, sim_score: float,
                          matched: list[str], missing: list[str],
                          missing_keywords: list[str], tips: list[str]) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# Resume & Job Description Match Report",
        f"*Generated on: {timestamp}*",
        "",
        "## Match Summary",
        f"- **Overall ATS Match Score:** {overall_score}%",
        f"- **Skill Match Rate:** {skill_match_pct}% ({len(matched)}/{len(matched) + len(missing)})",
        f"- **TF-IDF Text Similarity:** {sim_score}%",
        "",
        "## Matched Technical Skills",
        ", ".join(matched) if matched else "None detected",
        "",
        "## Missing Technical Skills",
        ", ".join(missing) if missing else "None - all detected JD skills covered!",
        "",
        "## Missing High-Frequency JD Keywords",
        ", ".join(missing_keywords) if missing_keywords else "None",
        "",
        "## Actionable Recommendations",
    ]
    lines.extend([f"- {t}" for t in tips])
    return "\n".join(lines)

def build_pdf_report(overall_score: float, skill_match_pct: float, sim_score: float,
                     matched: list[str], missing: list[str],
                     missing_keywords: list[str], tips: list[str]) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    def safe_text(text: str) -> str:
        return text.encode("latin-1", "replace").decode("latin-1")

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Resume & Job Description Match Report", ln=True)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. Match Summary", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Overall ATS Match Score: {overall_score}%", ln=True)
    pdf.cell(0, 7, f"Skill Match Rate: {skill_match_pct}% ({len(matched)}/{len(matched) + len(missing)})", ln=True)
    pdf.cell(0, 7, f"TF-IDF Text Similarity: {sim_score}%", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. Technical Skills Breakdown", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, safe_text(f"Matched Skills: {', '.join(matched) if matched else 'None'}"))
    pdf.ln(2)
    pdf.multi_cell(0, 7, safe_text(f"Missing Skills: {', '.join(missing) if missing else 'None'}"))
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3. Missing High-Frequency JD Keywords", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, safe_text(", ".join(missing_keywords) if missing_keywords else "Good coverage"))
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "4. Actionable Recommendations", ln=True)
    pdf.set_font("Helvetica", "", 11)
    for tip in tips:
        pdf.multi_cell(0, 7, safe_text(f"- {tip}"))
        pdf.ln(1)

    return bytes(pdf.output())
