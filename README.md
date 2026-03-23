# ◈ ResumeIQ — AI Resume Analyzer & Job Recommender

## Setup
```bash
pip install flask scikit-learn PyPDF2 numpy --only-binary=:all:
```

## Place model files in model/
- resume_model.pkl
- tfidf.pkl
- label_encoder.pkl
- model_meta.json (optional)

## Run
```bash
python app.py
# Open http://127.0.0.1:5000
```

## API
POST /analyze  (multipart/form-data, field: 'resume')
Returns: category, ats_score, skills_found, missing_skills, jobs
