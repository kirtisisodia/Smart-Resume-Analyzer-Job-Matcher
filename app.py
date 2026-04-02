import streamlit as st
import utils
import time

st.set_page_config(page_title="Smart Resume Analyzer", page_icon="📄", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }
    .stButton>button {
        width: 100%;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("📄 Smart Resume Analyzer & Job Matcher")
st.markdown("### Optimize your resume for the job you want!")
st.markdown("Upload your resume and paste a job description to get a match score, skill gap analysis, and recommendations.")

# Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Upload Resume")
    uploaded_file = st.file_uploader("Upload your Resume (PDF or DOCX)", type=["pdf", "docx"])

with col2:
    st.subheader("2. Job Description")
    job_description = st.text_area("Paste the Job Description here", height=200, placeholder="Paste the JD here...")

# Analysis Section
if st.button("Analyze Resume", type="primary"):
    if uploaded_file is not None and job_description:
        with st.spinner("Analyzing resume..."):
            # Simulate processing time for better UX
            time.sleep(1)
            
            # Extract Text
            try:
                if uploaded_file.name.endswith(".pdf"):
                    resume_text = utils.extract_text_from_pdf(uploaded_file)
                elif uploaded_file.name.endswith(".docx"):
                    resume_text = utils.extract_text_from_docx(uploaded_file)
                else:
                    resume_text = ""
                    st.error("Unsupported file format.")
                
                if resume_text:
                    # 1. Match Score
                    match_score = utils.calculate_match_score(resume_text, job_description)
                    
                    # 2. Skill Gap Analysis
                    gap_analysis = utils.analyze_skill_gap(resume_text, job_description)
                    
                    # 3. Recommendations
                    recommendations = utils.recommend_roles(resume_text)
                    
                    # --- Results Display ---
                    st.markdown("---")
                    st.header("📊 Analysis Results")
                    
                    # Score Metric
                    score_col1, score_col2, score_col3 = st.columns([1,2,1])
                    with score_col2:
                        st.markdown(f"<h1 style='text-align: center; color: #4CAF50;'>{match_score}% Match</h1>", unsafe_allow_html=True)
                        st.progress(match_score / 100)
                        if match_score >= 80:
                            st.success("Great match! Your resume aligns well with the job description.")
                        elif match_score >= 50:
                            st.warning("Good match, but there's room for improvement.")
                        else:
                            st.error("Low match. Consider tailoring your resume further.")

                    # Skills Analysis
                    st.subheader("🧩 Skill Gap Analysis")
                    skill_col1, skill_col2 = st.columns(2)
                    
                    with skill_col1:
                        st.markdown("### ✅ Matching Skills")
                        if gap_analysis["matching_skills"]:
                            for skill in gap_analysis["matching_skills"]:
                                st.markdown(f"- **{skill.title()}**")
                        else:
                            st.write("No direct skill matches found based on our database.")
                            
                    with skill_col2:
                        st.markdown("### ⚠️ Missing Skills")
                        if gap_analysis["missing_skills"]:
                            for skill in gap_analysis["missing_skills"]:
                                st.markdown(f"- <span style='color:red'>{skill.title()}</span>", unsafe_allow_html=True)
                        else:
                            st.write("No missing skills identified from the job description!")

                    # Recommendations
                    st.markdown("---")
                    st.subheader("🚀 Job Role Recommendations")
                    st.write("Based on the skills found in your resume, you might also be suited for:")
                    
                    rec_cols = st.columns(len(recommendations))
                    for idx, role in enumerate(recommendations):
                        with rec_cols[idx]:
                            st.info(f"**{role}**")
                            
            except Exception as e:
                st.error(f"An error occurred during analysis: {e}")
                
    else:
        st.warning("Please upload a resume AND provide a job description.")
