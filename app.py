from flask import Flask, request, render_template, jsonify
from dotenv import load_dotenv
import requests, os, re, sqlite3, smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import fitz
from docx import Document
from datetime import datetime

NOISE_PHRASES = {
    "candidate", "ideal candidate", "strong knowledge", "knowledge",
    "experience", "ideal", "plus", "variety", "practice", "practices",
    "development practices", "agile development practices", "concepts",
    "applications", "projects", "skills", "ability", "understanding",
    "proficiency", "familiarity", "background", "requirements",
    "senior engineers", "senior", "junior", "degree", "graduation",
    "students", "motivated", "key responsibilities", "responsibilities",
    "role", "job title", "title", "location", "remote", "hybrid",
    "qualifications", "related field", "field", "features", "libraries",
    "manipulation", "management", "full lifecycle", "lifecycle",
    "solid understanding", "strong understanding", "good understanding",
    "production deployment", "deployment", "familiarity",
    "algorithms", "datasets", "growing data", "actionable insights",
    "business problems", "intelligent applications", "web applications",
    "core web applications", "backend apis", "key responsibilities",
    "job description", "hybrid job description", "engineering team",
    "professional summary", "summary", "education", "bachelor",
    "science", "technology", "national university", "university",
    "intern", "internship", "may", "aug", "jun", "jul", "jan",
    "feb", "mar", "apr", "sep", "oct", "nov", "dec",
    "hours", "manual work", "hands-on", "tools", "macros",
    "vlookup", "pivot tables", "visualization", "reporting processes",
    "weekly performance reports", "regional performance",
    "seasonal sales trends", "repetitive data entry task",
    "retail sales dashboard project", "academic project",
    "proven ability", "excellent problem-solving skills",
    "strong analytical background", "detail-oriented recent graduate",
    "strong programming skills", "data-driven solutions",
    "data-driven decision-making", "analytical background",
    "problem-solving skills", "recent graduate", "graduation",
    "bulawayo", "zimbabwe", "sarah moyo", "james mwangi",
    "analytics team", "engineering team", "quantcorp analytics",
    "sarahmoyo professional summary", "top-performing product categories",
    "50,000 sales records", "advanced microsoft excel", "advanced excel",
    "basic python scripts", "complex sql queries", "statistical analysis",
    "exploratory data analysis", "statistical modeling",
    "technical skills data analysis", "interactive power bi dashboard",
    "cloud-based ai services", "cloud ai endpoints", "ai feature development",
    "machine learning principles", "nlp techniques", "text classification",
    "entity extraction", "data cleaning programming"
}

SYNONYMS = {
    "cloud computing": "cloud platforms",
    "cloud computing concepts": "cloud platforms",
    "cloud services": "cloud platforms",
    "version control": "git version control",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "deep learning": "machine learning",
    "neural networks": "machine learning",
    "tensorflow": "tensorflow",
    "keras": "tensorflow",
}
def normalise(phrase):
    return SYNONYMS.get(phrase.lower().strip(), phrase.lower().strip())

load_dotenv(r"C:\Users\user\Desktop\DB\phase2b\.env", encoding="utf-8")

app = Flask(__name__, template_folder=r"C:\Users\user\Desktop\DB\phase2b", static_folder=r"C:\Users\user\Desktop\DB\phase2b", static_url_path="/static")

KEY = os.getenv("KEY")
ENDPOINT = "https://obreeze-ai-hub.cognitiveservices.azure.com/"
HEADERS = {"Ocp-Apim-Subscription-Key": KEY, "Content-Type": "application/json"}

EMAIL = os.getenv("EMAIL")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
DB_PATH = r"C:\Users\user\Desktop\DB\phase2b\applicants.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS applicants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        name TEXT,
        email TEXT,
        score REAL,
        matched INTEGER,
        missing INTEGER,
        recommendation TEXT,
        email_sent TEXT,
        cv_text TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS job_descriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        description TEXT,
        timestamp TEXT
    )''')
    conn.commit()
    conn.close()

def save_applicant(name, email, score, matched, missing, recommendation, email_sent, cv_text):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO applicants
        (timestamp, name, email, score, matched, missing, recommendation, email_sent, cv_text)
        VALUES (?,?,?,?,?,?,?,?,?)''', (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        name, email, score, matched, missing, recommendation, email_sent, cv_text
    ))
    conn.commit()
    conn.close()

def get_applicants():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM applicants ORDER BY score DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def extract_text_from_file(file):
    filename = file.filename.lower()
    if filename.endswith(".pdf"):
        data = file.read()
        doc = fitz.open(stream=data, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text.strip()
    elif filename.endswith(".docx"):
        from io import BytesIO
        doc = Document(BytesIO(file.read()))
        return "\n".join([p.text for p in doc.paragraphs]).strip()
    else:
        return file.read().decode("utf-8", errors="ignore").strip()
    
def send_email(to_email, to_name, score, matched, missing, recommendation_text):
    if score >= 70:
        subject = "Your Application — We Would Like to Move Forward"
        body = f"""Dear {to_name},

Thank you for submitting your application.

We have reviewed your CV and we are pleased to inform you that your profile is a strong match for the role with a match score of {score}%.

You matched {matched} out of {matched + missing} key requirements. We will be in touch shortly with next steps.

Kind regards,
HR Team"""
    else:
        subject = "Your Application — Update"
        body = f"""Dear {to_name},

Thank you for submitting your application.

We have reviewed your CV and your current match score is {score}%. While your profile shows promise, there are some gaps in the following areas: {", ".join(missing[:5])}.

We encourage you to develop these skills and apply again in the future.

Kind regards,
HR Team"""

    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return "sent"
    except Exception as e:
        print(f"Email error: {e}")
        return "failed"
    


def extract_keyphrases(text):
    body = {"documents": [{"id": "1", "language": "en", "text": text}]}
    response = requests.post(ENDPOINT + "text/analytics/v3.1/keyPhrases", headers=HEADERS, json=body).json()
    return [p.lower().strip() for p in response["documents"][0]["keyPhrases"]]

def extract_entities(text):
    body = {"documents": [{"id": "1", "language": "en", "text": text}]}
    response = requests.post(ENDPOINT + "text/analytics/v3.1/entities/recognition/general", headers=HEADERS, json=body).json()
    useful = ["Skill", "Organization", "Product", "PersonType"]
    return [e["text"].lower().strip() for e in response["documents"][0]["entities"] if e["category"] in useful]

def get_sentiment(text):
    body = {"documents": [{"id": "1", "language": "en", "text": text}]}
    response = requests.post(ENDPOINT + "text/analytics/v3.1/sentiment", headers=HEADERS, json=body).json()
    doc = response["documents"][0]
    return doc["sentiment"], round(doc["confidenceScores"][doc["sentiment"]] * 100, 1)

def calculate_match(jd_phrases, cv_phrases, jd_entities, cv_entities):
    jd_all = set([normalise(p) for p in jd_phrases + jd_entities if p not in NOISE_PHRASES and len(p) > 2])
    cv_all = set([normalise(p) for p in cv_phrases + cv_entities if p not in NOISE_PHRASES and len(p) > 2])

    matched = []
    missing = []

    for term in jd_all:
        found = False
        for cv_term in cv_all:
            if term in cv_term or cv_term in term:
                found = True
                break
        if found:
            matched.append(term)
        else:
            missing.append(term)

    score = round(len(matched) / len(jd_all) * 100, 1) if jd_all else 0
    return matched, missing, score

def get_recommendation(score):
    if score >= 80:
        return "strong", "Your CV is a strong match for this role. Focus on tailoring your cover letter and highlighting your most relevant experience."
    elif score >= 60:
        return "good", "Your CV is a good match. Consider adding the missing skills to strengthen your application. A few targeted improvements could make a big difference."
    elif score >= 40:
        return "moderate", "Your CV partially matches this role. You are missing several key requirements. Consider upskilling in the missing areas before applying."
    else:
        return "weak", "Your CV is not a strong match for this role yet. Significant gaps exist between your profile and the job requirements."

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyse", methods=["POST"])
def analyse():
    jd = request.form.get("job_description", "").strip()
    applicant_name = request.form.get("applicant_name", "").strip()
    applicant_email = request.form.get("applicant_email", "").strip()
    cv_file = request.files.get("cv_file")

    if not jd or not cv_file or not applicant_name or not applicant_email:
        return jsonify({"error": "All fields are required"})

    cv_text = extract_text_from_file(cv_file)

    if not cv_text:
        return jsonify({"error": "Could not extract text from CV file"})

    jd_phrases = extract_keyphrases(jd)
    cv_phrases = extract_keyphrases(cv_text)
    jd_entities = extract_entities(jd)
    cv_entities = extract_entities(cv_text)
    matched, missing, score = calculate_match(jd_phrases, cv_phrases, jd_entities, cv_entities)
    jd_sentiment, jd_conf = get_sentiment(jd)
    recommendation_level, recommendation_text = get_recommendation(score)

    email_status = send_email(applicant_email, applicant_name, score, len(matched), missing, recommendation_text)
    save_applicant(applicant_name, applicant_email, score, len(matched), len(missing), recommendation_level, email_status, cv_text[:500])

    return jsonify({
        "score": score,
        "matched": matched,
        "missing": missing,
        "jd_phrases": jd_phrases,
        "cv_phrases": cv_phrases,
        "jd_sentiment": jd_sentiment,
        "jd_conf": jd_conf,
        "recommendation_level": recommendation_level,
        "recommendation_text": recommendation_text,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "total_count": len(matched) + len(missing),
        "email_status": email_status,
        "applicant_name": applicant_name,
        "cv_preview": cv_text[:200]
    })

@app.route("/applicants")
def applicants():
    rows = get_applicants()
    return render_template("applicants.html", applicants=[{
        "id": r[0], "timestamp": r[1], "name": r[2], "email": r[3],
        "score": r[4], "matched": r[5], "missing": r[6],
        "recommendation": r[7], "email_sent": r[8]
    } for r in rows])

@app.route("/apply")
def apply():
    return render_template("apply.html")

@app.route("/apply/submit", methods=["POST"])
def apply_submit():
    jd = get_active_jd()
    if not jd:
        return jsonify({"error": "No active job posting available at this time."})

    applicant_name = request.form.get("applicant_name", "").strip()
    applicant_email = request.form.get("applicant_email", "").strip()
    cv_file = request.files.get("cv_file")

    if not applicant_name or not applicant_email or not cv_file:
        return jsonify({"error": "All fields are required"})

    cv_text = extract_text_from_file(cv_file)
    if not cv_text:
        return jsonify({"error": "Could not extract text from CV file"})

    jd_phrases = extract_keyphrases(jd)
    cv_phrases = extract_keyphrases(cv_text)
    jd_entities = extract_entities(jd)
    cv_entities = extract_entities(cv_text)
    matched, missing, score = calculate_match(jd_phrases, cv_phrases, jd_entities, cv_entities)
    recommendation_level, recommendation_text = get_recommendation(score)
    email_status = send_email(applicant_email, applicant_name, score, len(matched), missing, recommendation_text)
    save_applicant(applicant_name, applicant_email, score, len(matched), len(missing), recommendation_level, email_status, cv_text[:500])

    return jsonify({
        "success": True,
        "message": "Your CV has been received and analysed. Please check your email for feedback.",
        "score": score,
        "recommendation_level": recommendation_level
    })

@app.route("/save-jd", methods=["POST"])
def save_jd_route():
    description = request.json.get("description", "").strip()
    if not description:
        return jsonify({"error": "No description provided"})
    save_jd(description)
    return jsonify({"success": True, "message": "Job description saved successfully"})

@app.route("/get-jd")
def get_jd_route():
    jd = get_active_jd()
    return jsonify({"description": jd or ""})

@app.route("/stats")
def stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM applicants")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM applicants WHERE score >= 70")
    strong = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM applicants WHERE score < 40")
    weak = c.fetchone()[0]
    conn.close()
    return jsonify({"total": total, "strong": strong, "weak": weak})

def get_active_jd():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT description FROM job_descriptions ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row[0] if row else None

def save_jd(description):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO job_descriptions (description, timestamp) VALUES (?,?)",
              (description, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    os.chdir(r"C:\Users\user\Desktop\DB\phase2b")
    init_db()
    app.run(debug=True)