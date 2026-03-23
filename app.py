"""
══════════════════════════════════════════════════════
  AI Resume Analyzer & Job Recommendation System
  app.py — Flask Backend
══════════════════════════════════════════════════════
Run:  python app.py
URL:  http://127.0.0.1:5000
"""

import os
import re
import json
import pickle
import string
import numpy as np
from flask import Flask, request, jsonify, render_template

# PDF extraction
try:
    import PyPDF2
    PDF_OK = True
except ImportError:
    PDF_OK = False
    print("⚠  PyPDF2 not installed — run: pip install PyPDF2")

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024   # 10 MB limit

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, 'model')

# ── Skill database ─────────────────────────────────────
SKILLS_DB = {
    "Data Science":       ["python","machine learning","deep learning","tensorflow","keras","pytorch",
                           "pandas","numpy","scikit-learn","matplotlib","seaborn","sql","r","statistics",
                           "data visualization","nlp","computer vision","spark","hadoop","tableau","power bi"],
    "Web Development":    ["html","css","javascript","react","angular","vue","node.js","express","django",
                           "flask","rest api","graphql","mongodb","postgresql","mysql","git","docker",
                           "typescript","bootstrap","tailwind","next.js"],
    "Android":            ["java","kotlin","android studio","xml","firebase","room","retrofit","mvvm",
                           "jetpack compose","gradle","sqlite","google play","flutter","dart"],
    "iOS":                ["swift","objective-c","xcode","uikit","swiftui","core data","arkit",
                           "cocoapods","app store","combine","realm"],
    "DevOps":             ["docker","kubernetes","jenkins","ci/cd","terraform","ansible","aws","azure",
                           "gcp","linux","bash","git","nginx","monitoring","prometheus","grafana"],
    "Cybersecurity":      ["network security","penetration testing","ethical hacking","kali linux",
                           "nmap","metasploit","wireshark","firewall","encryption","siem","iso 27001",
                           "vulnerability assessment","python","bash"],
    "Database":           ["sql","mysql","postgresql","mongodb","redis","oracle","sqlite","nosql",
                           "database design","query optimization","stored procedures","indexing"],
    "Business Analyst":   ["excel","power bi","tableau","sql","business intelligence","requirements",
                           "stakeholder management","agile","scrum","jira","data analysis","reporting"],
    "HR":                 ["recruitment","talent acquisition","onboarding","hrms","payroll","training",
                           "performance management","employee relations","compliance","excel"],
    "Marketing":          ["seo","sem","google analytics","social media","content marketing","email marketing",
                           "hubspot","salesforce","copywriting","ppc","brand strategy"],
}

# All unique skills flat list
ALL_SKILLS = sorted(set(s for skills in SKILLS_DB.values() for s in skills))

# Job recommendations per category
JOB_RECOMMENDATIONS = {
    "Data Science": [
        {"title": "Data Scientist",          "company": "Top Tech Firms",     "match": 95, "location": "Remote / Bangalore"},
        {"title": "ML Engineer",             "company": "AI Startups",        "match": 90, "location": "Hyderabad / Pune"},
        {"title": "Data Analyst",            "company": "MNCs & Consulting",  "match": 85, "location": "Mumbai / Delhi"},
        {"title": "Research Scientist",      "company": "R&D Labs",           "match": 80, "location": "Bangalore / Remote"},
    ],
    "Web Development": [
        {"title": "Full Stack Developer",    "company": "Product Companies",  "match": 95, "location": "Remote / Bangalore"},
        {"title": "Frontend Engineer",       "company": "SaaS Companies",     "match": 90, "location": "Pune / Hyderabad"},
        {"title": "Backend Developer",       "company": "Fintech / Edtech",   "match": 88, "location": "Mumbai / Remote"},
        {"title": "React Developer",         "company": "Digital Agencies",   "match": 85, "location": "Delhi / Bangalore"},
    ],
    "Android": [
        {"title": "Android Developer",       "company": "Mobile Startups",    "match": 95, "location": "Bangalore / Remote"},
        {"title": "Mobile App Engineer",     "company": "Product Companies",  "match": 90, "location": "Hyderabad / Pune"},
        {"title": "Flutter Developer",       "company": "Cross-Platform",     "match": 85, "location": "Remote / Chennai"},
    ],
    "iOS": [
        {"title": "iOS Developer",           "company": "Apple Ecosystem",    "match": 95, "location": "Bangalore / Remote"},
        {"title": "Swift Engineer",          "company": "Fintech Companies",  "match": 90, "location": "Mumbai / Delhi"},
    ],
    "DevOps": [
        {"title": "DevOps Engineer",         "company": "Cloud Companies",    "match": 95, "location": "Remote / Bangalore"},
        {"title": "Site Reliability Engineer","company": "Big Tech",          "match": 92, "location": "Hyderabad / Remote"},
        {"title": "Cloud Architect",         "company": "Consulting Firms",   "match": 88, "location": "Bangalore / Mumbai"},
    ],
    "Cybersecurity": [
        {"title": "Security Analyst",        "company": "Banks & BFSI",       "match": 95, "location": "Mumbai / Delhi"},
        {"title": "Penetration Tester",      "company": "Security Firms",     "match": 92, "location": "Bangalore / Remote"},
        {"title": "SOC Analyst",             "company": "MNCs",               "match": 87, "location": "Hyderabad / Noida"},
    ],
    "Database": [
        {"title": "Database Administrator",  "company": "Enterprises",        "match": 93, "location": "Bangalore / Delhi"},
        {"title": "Data Engineer",           "company": "Analytics Firms",    "match": 90, "location": "Pune / Remote"},
    ],
    "Business Analyst": [
        {"title": "Business Analyst",        "company": "IT Consulting",      "match": 95, "location": "Mumbai / Bangalore"},
        {"title": "Product Analyst",         "company": "Product Startups",   "match": 90, "location": "Bangalore / Delhi"},
        {"title": "BI Analyst",              "company": "MNCs",               "match": 85, "location": "Hyderabad / Pune"},
    ],
    "HR": [
        {"title": "HR Manager",              "company": "All Industries",     "match": 93, "location": "Mumbai / Delhi"},
        {"title": "Talent Acquisition Lead", "company": "Tech Companies",     "match": 90, "location": "Bangalore / Remote"},
    ],
    "Marketing": [
        {"title": "Digital Marketing Manager","company": "E-commerce",        "match": 93, "location": "Mumbai / Delhi"},
        {"title": "SEO Specialist",          "company": "Agencies",           "match": 88, "location": "Remote / Bangalore"},
        {"title": "Growth Marketer",         "company": "Startups",           "match": 85, "location": "Bangalore / Mumbai"},
    ],
}

DEFAULT_JOBS = [
    {"title": "Software Engineer",       "company": "Various Companies", "match": 75, "location": "India / Remote"},
    {"title": "Junior Developer",        "company": "Startups",          "match": 70, "location": "Bangalore / Pune"},
    {"title": "Technical Analyst",       "company": "IT Companies",      "match": 68, "location": "India"},
]


# ── Load model artifacts ────────────────────────────────
def load_artifacts():
    try:
        with open(os.path.join(MODEL_DIR, 'resume_model.pkl'),  'rb') as f:
            model = pickle.load(f)
        with open(os.path.join(MODEL_DIR, 'tfidf.pkl'),         'rb') as f:
            tfidf = pickle.load(f)
        with open(os.path.join(MODEL_DIR, 'label_encoder.pkl'), 'rb') as f:
            le = pickle.load(f)

        meta = {}
        meta_path = os.path.join(MODEL_DIR, 'model_meta.json')
        if os.path.exists(meta_path):
            with open(meta_path) as f:
                meta = json.load(f)

        print("✔  Model artifacts loaded.")
        return model, tfidf, le, meta
    except FileNotFoundError as e:
        print(f"⚠  {e} — place .pkl files in model/ folder")
        return None, None, None, {}

MODEL, TFIDF, LABEL_ENC, META = load_artifacts()


# ── Helpers ────────────────────────────────────────────
def extract_text_from_pdf(file_stream) -> str:
    """Extract raw text from uploaded PDF."""
    if not PDF_OK:
        raise RuntimeError("PyPDF2 not installed")
    reader = PyPDF2.PdfReader(file_stream)
    text = ""
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text.strip()


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', ' ', text)
    text = re.sub(r'\S+@\S+', ' ', text)
    text = re.sub(r'\d+', ' ', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_skills(text: str) -> list:
    """Find known skills mentioned in the resume text."""
    text_lower = text.lower()
    found = []
    for skill in ALL_SKILLS:
        # Word-boundary match for short skills
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def compute_ats_score(text: str, skills_found: list, category: str) -> dict:
    """
    Heuristic ATS score based on:
    - Skill coverage for the predicted category  (40 pts)
    - Resume length / content richness           (20 pts)
    - Keyword density                            (20 pts)
    - Presence of key sections                   (20 pts)
    """
    score = 0
    breakdown = {}

    # 1. Skill coverage
    cat_skills = SKILLS_DB.get(category, ALL_SKILLS[:20])
    matched = [s for s in skills_found if s in cat_skills]
    skill_score = min(40, int((len(matched) / max(len(cat_skills), 1)) * 40))
    breakdown['Skill Match'] = skill_score
    score += skill_score

    # 2. Length score
    words = len(text.split())
    length_score = min(20, int((min(words, 600) / 600) * 20))
    breakdown['Content Richness'] = length_score
    score += length_score

    # 3. Keyword density
    kw_score = min(20, len(skills_found) * 2)
    breakdown['Keyword Density'] = kw_score
    score += kw_score

    # 4. Section detection
    sections = ['education','experience','skills','projects','certifications',
                'objective','summary','achievements','internship']
    found_sections = sum(1 for s in sections if s in text.lower())
    section_score = min(20, found_sections * 4)
    breakdown['Section Structure'] = section_score
    score += section_score

    return {'total': min(score, 100), 'breakdown': breakdown}


def get_missing_skills(category: str, found_skills: list) -> list:
    cat_skills = SKILLS_DB.get(category, [])
    return [s for s in cat_skills if s not in found_skills][:10]


# ── Routes ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', model_loaded=(MODEL is not None))


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    POST /analyze  (multipart/form-data)
    File field: 'resume'  (PDF)

    Returns JSON with:
      category, confidence, ats_score, skills_found,
      missing_skills, jobs, word_count, char_count
    """
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded. Please attach a PDF.'}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are supported.'}), 400

    # ── Extract text ──
    try:
        raw_text = extract_text_from_pdf(file.stream)
    except Exception as e:
        return jsonify({'error': f'Could not read PDF: {str(e)}'}), 500

    if len(raw_text.strip()) < 50:
        return jsonify({'error': 'Resume text too short or PDF is image-based (scanned). Please use a text-based PDF.'}), 400

    cleaned = clean_text(raw_text)

    # ── Predict category ──
    category   = "Data Science"   # fallback
    confidence = None

    if MODEL and TFIDF and LABEL_ENC:
        try:
            vec   = TFIDF.transform([cleaned])
            pred  = MODEL.predict(vec)[0]
            category = str(LABEL_ENC.inverse_transform([pred])[0])
            if hasattr(MODEL, 'predict_proba'):
                proba      = MODEL.predict_proba(vec)[0]
                confidence = round(float(np.max(proba)) * 100, 1)
        except Exception as e:
            print(f"Prediction error: {e}")
            # fallback: detect by skill count
            best_cat, best_count = "Data Science", 0
            for cat, skills in SKILLS_DB.items():
                count = sum(1 for s in skills if s in cleaned)
                if count > best_count:
                    best_cat, best_count = cat, count
            category = best_cat
    else:
        # No model — heuristic fallback
        best_cat, best_count = "Data Science", 0
        for cat, skills in SKILLS_DB.items():
            count = sum(1 for s in skills if s in cleaned)
            if count > best_count:
                best_cat, best_count = cat, count
        category = best_cat

    # ── Skills & ATS ──
    skills_found   = extract_skills(raw_text)
    ats            = compute_ats_score(raw_text, skills_found, category)
    missing_skills = get_missing_skills(category, skills_found)
    jobs           = JOB_RECOMMENDATIONS.get(category, DEFAULT_JOBS)

    return jsonify({
        'category'      : category,
        'confidence'    : confidence,
        'ats_score'     : ats['total'],
        'ats_breakdown' : ats['breakdown'],
        'skills_found'  : skills_found,
        'missing_skills': missing_skills,
        'jobs'          : jobs,
        'word_count'    : len(raw_text.split()),
        'char_count'    : len(raw_text),
        'model_used'    : MODEL is not None,
    })


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'model_loaded': MODEL is not None,
                    'pdf_ok': PDF_OK})


if __name__ == '__main__':
    print("\n" + "═"*55)
    print("  ◈  AI Resume Analyzer & Job Recommender")
    print(f"  PDF support : {'✔' if PDF_OK else '✘  pip install PyPDF2'}")
    print(f"  ML model    : {'✔ loaded' if MODEL else '⚠  place .pkl in model/'}")
    print("  URL         : http://127.0.0.1:5000")
    print("═"*55 + "\n")
    app.run(debug=True, port=5000)
