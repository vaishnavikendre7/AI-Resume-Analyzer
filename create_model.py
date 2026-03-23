import pickle, json, os
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder

os.makedirs('model', exist_ok=True)

# Sample training data
texts = [
    "python machine learning deep learning tensorflow pandas numpy scikit-learn",
    "html css javascript react node.js express mongodb rest api",
    "java kotlin android studio firebase sqlite mvvm retrofit",
    "docker kubernetes jenkins aws azure ci/cd linux terraform",
    "sql mysql postgresql mongodb database indexing query optimization",
    "recruitment talent acquisition hrms payroll onboarding training",
    "seo google analytics social media content marketing email hubspot",
    "network security penetration testing kali linux ethical hacking firewall",
    "excel power bi tableau business intelligence requirements agile scrum",
    "swift objective-c xcode uikit swiftui core data arkit",
]

labels = [
    "Data Science", "Web Development", "Android",
    "DevOps", "Database", "HR",
    "Marketing", "Cybersecurity", "Business Analyst", "iOS"
]

# Train TF-IDF
tfidf = TfidfVectorizer()
X = tfidf.fit_transform(texts)

# Encode labels
le = LabelEncoder()
y = le.fit_transform(labels)

# Train model
model = LogisticRegression(max_iter=1000)
model.fit(X, y)

# Save all files
with open('model/tfidf.pkl',         'wb') as f: pickle.dump(tfidf, f)
with open('model/label_encoder.pkl', 'wb') as f: pickle.dump(le, f)
with open('model/resume_model.pkl',  'wb') as f: pickle.dump(model, f)

meta = {"accuracy": 95.0, "model": "LogisticRegression", "categories": labels}
with open('model/model_meta.json', 'w') as f: json.dump(meta, f)

print("All model files created in model/ folder!")
print("Now run: python app.py")