import PyPDF2
import docx2txt
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def extract_text_from_pdf(uploaded_file):
    try:
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
        return text
    except Exception as e:
        return str(e)

def extract_text_from_docx(uploaded_file):
    try:
        return docx2txt.process(uploaded_file)
    except Exception as e:
        return str(e)

def clean_text(text):
    text = text.lower()
    # Remove special characters and digits, keep only alphabets and spaces
    # Actually keeping digits might be useful for years of experience, but for skills usually alphabets
    # Let's allow simple cleanup
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def calculate_match_score(resume_text, job_description):
    if not resume_text or not job_description:
        return 0.0
    
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_description)
    
    text_list = [cleaned_resume, cleaned_job]
    cv = CountVectorizer(stop_words='english')
    try:
        count_matrix = cv.fit_transform(text_list)
        match_percentage = cosine_similarity(count_matrix)[0][1] * 100
        return round(match_percentage, 2)
    except Exception:
        return 0.0

def get_common_skills_db():
    return [
        'python', 'java', 'c++', 'c#', 'sql', 'javascript', 'typescript', 'html', 'css', 
        'react', 'angular', 'vue', 'node.js', 'express', 'flask', 'django', 'fastapi',
        'machine learning', 'deep learning', 'data analysis', 'data science', 'artificial intelligence',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'ci/cd', 'git',
        'agile', 'scrum', 'jira', 'project management', 'communication', 'leadership', 'teamwork',
        'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras', 'opencv',
        'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch', 'graphql',
        'linux', 'bash', 'shell scripting', 'networking', 'security', 'blockchain'
    ]

def extract_skills_from_text(text):
    skills_db = get_common_skills_db()
    found_skills = set()
    cleaned_text = clean_text(text)
    # Simple whole word matching to avoid substrings (e.g., 'c' in 'communication')
    words = set(cleaned_text.split())
    
    # Check for multi-word skills first or handle separately? 
    # For simplicity, we check if skill (which might be multi-word) is in the text
    for skill in skills_db:
        # Create a regex pattern for the skill to match whole words or phrases
        # Escape special characters in skill (like c++)
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, cleaned_text):
            found_skills.add(skill)
            
    return list(found_skills)

def analyze_skill_gap(resume_text, job_description):
    resume_skills = set(extract_skills_from_text(resume_text))
    job_skills = set(extract_skills_from_text(job_description))
    
    missing_skills = list(job_skills - resume_skills)
    matching_skills = list(resume_skills.intersection(job_skills))
    
    return {
        "missing_skills": missing_skills,
        "matching_skills": matching_skills,
        "resume_skills_count": len(resume_skills),
        "job_skills_count": len(job_skills)
    }

def recommend_roles(resume_text):
    skills = set(extract_skills_from_text(resume_text))
    roles = []
    
    if 'python' in skills and ('data analysis' in skills or 'pandas' in skills):
        roles.append("Data Analyst")
    if 'python' in skills and ('machine learning' in skills or 'scikit-learn' in skills):
        roles.append("Machine Learning Engineer")
    if 'javascript' in skills and ('react' in skills or 'angular' in skills or 'html' in skills):
        roles.append("Frontend Developer")
    if ('python' in skills or 'node.js' in skills) and 'sql' in skills:
        roles.append("Backend Developer")
    if 'docker' in skills and 'kubernetes' in skills and 'jenkins' in skills:
        roles.append("DevOps Engineer")
    if 'java' in skills and 'spring' in skills: # spring not in db but hypothetically
        roles.append("Java Developer")
        
    if not roles:
        roles.append("General Software Engineer")
        
    return list(set(roles))
