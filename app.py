import streamlit as st
from analyzer import (
    extract_pdf_text, compute_similarity, analyze_skills,
    get_top_missing_keywords, generate_offline_recommendations,
    build_markdown_report, build_pdf_report
)

st.set_page_config(page_title="Offline Resume & JD Matcher", layout="wide")
st.title("Resume & Job Description Matcher (100% Offline NLP)")
st.caption("Evaluate ATS keyword alignment, skill gaps, and export PDF/Markdown reports.")

col1, col2 = st.columns(2)
with col1:
    uploaded_resume = st.file_uploader("Upload Your Resume (PDF)", type=["pdf"])
with col2:
    jd_input = st.text_area("Paste Target Job Description", height=220)

if st.button("Analyze Resume Match", type="primary"):
    if not uploaded_resume or not jd_input.strip():
        st.warning("Please upload a PDF resume and paste a job description first.")
    else:
        resume_text = extract_pdf_text(uploaded_resume)
        if not resume_text:
            st.error("Could not extract text. Please upload a text-based PDF.")
        else:
            sim_score = compute_similarity(resume_text, jd_input)
            matched, missing = analyze_skills(resume_text, jd_input)
            total_jd_skills = len(matched) + len(missing)
            skill_match_pct = round((len(matched) / total_jd_skills) * 100, 1) if total_jd_skills else sim_score
            overall_score = round((0.6 * skill_match_pct) + (0.4 * sim_score), 1)
            missing_keywords = get_top_missing_keywords(resume_text, jd_input)
            tips = generate_offline_recommendations(resume_text, matched, missing)

            st.divider()
            m1, m2, m3 = st.columns(3)
            m1.metric("Overall ATS Match", f"{overall_score}%")
            m2.metric("Skill Match Rate", f"{skill_match_pct}% ({len(matched)}/{total_jd_skills})")
            m3.metric("TF-IDF Similarity", f"{sim_score}%")

            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Matched Technical Skills")
                st.success(", ".join(matched) if matched else "No exact skill keywords matched.")
            with c2:
                st.subheader("Missing Technical Skills")
                st.warning(", ".join(missing) if missing else "All detected JD skills covered!")

            st.subheader("Missing High-Frequency JD Terms")
            st.write(", ".join(missing_keywords) if missing_keywords else "Great keyword coverage.")

            st.subheader("Actionable Recommendations")
            for tip in tips:
                st.markdown(f"- {tip}")

            st.divider()
            st.subheader("Export Feedback Report")
            md_report = build_markdown_report(
                overall_score, skill_match_pct, sim_score, matched, missing, missing_keywords, tips
            )
            pdf_bytes = build_pdf_report(
                overall_score, skill_match_pct, sim_score, matched, missing, missing_keywords, tips
            )
            d1, d2 = st.columns(2)
            with d1:
                st.download_button("Download PDF Report", pdf_bytes, "resume_match_report.pdf",
                                   "application/pdf", use_container_width=True)
            with d2:
                st.download_button("Download Markdown Report", md_report, "resume_match_report.md",
                                   "text/markdown", use_container_width=True)
