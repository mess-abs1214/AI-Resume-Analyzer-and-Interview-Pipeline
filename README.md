# 🤖 Smart AI Resume Analyzer & Recruitment Pipeline

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Web_App-red)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-green)
![NLP](https://img.shields.io/badge/NLP-AI-orange)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)
![License](https://img.shields.io/badge/License-MIT-blue)

An end-to-end AI-powered recruitment platform that helps candidates optimize their resumes while enabling HR teams to efficiently manage recruitment, interview scheduling, candidate evaluation, and hiring decisions.

---

# 📌 Features

## 👤 Candidate Module

- Candidate Profile Management
- Resume Upload & Management
- Default Resume Selection
- Resume Parsing
- ATS Score Calculation
- AI Resume Feedback (Groq)
- Resume History
- Hybrid Job Recommendations
- Apply to Jobs
- Application History

---

## 🏢 HR Module

- HR Dashboard
- Create Job Posts
- Edit / Delete / Close / Reopen Jobs
- Candidate Ranking
- Interview Scheduling
- Custom Interview Question Bank
- Interview Feedback
- Hiring & Rejection Decisions
- Automatic Email Notifications (SMTP)

---

## 🛡 Admin Module

- User Management
- Job Management
- Application Monitoring
- Interview Monitoring
- Question Bank Management
- Live Analytics Dashboard
- Recruitment Statistics

---

# 🤖 AI Features

- Resume Parsing
- Skill Extraction
- ATS Resume Scoring
- Hybrid Job Recommendation
- TF-IDF Matching
- Semantic Similarity Matching
- AI Resume Feedback
- AI Interview Question Generation
- Candidate Ranking

---

# 🛠 Tech Stack

### Frontend

- Streamlit
- HTML
- CSS

### Backend

- Python
- SQLite

### AI / Machine Learning

- Scikit-learn
- Sentence Transformers
- NLP
- Groq API

### Libraries

- Pandas
- NumPy
- Plotly
- bcrypt
- pdfplumber
- python-docx
- python-dotenv

---

# 📂 Project Structure

```text
P1-AI Resume Analyzer/
│
├── app/
├── config/
├── database/
├── data_cleaned/
├── outputs/
├── src/
├── Screenshots/
├── uploads/
├── requirements.txt
├── README.md
└── .env
```

---

# 🗄 Database

The system uses SQLite and contains the following tables:

- Users
- Jobs
- Applications
- Interviews
- Candidate Profiles
- Candidate Resumes
- Resume History
- Question Bank
- Assigned Questions
- Recommended Jobs

---

# 🚀 Installation

## 1. Clone Repository

```bash
git clone https://github.com/yourusername/Smart-AI-Resume-Analyzer.git
```

```bash
cd Smart-AI-Resume-Analyzer
```

---

## 2. Create Virtual Environment

Windows

```powershell
python -m venv venv
```

Activate

```powershell
.\venv\Scripts\activate
```

---

## 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

---

## 4. Create `.env`

```env
GROQ_API_KEY=YOUR_GROQ_KEY

SMTP_EMAIL=YOUR_EMAIL
SMTP_APP_PASSWORD=YOUR_APP_PASSWORD
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

---

## 5. Run Application

```powershell
streamlit run app/streamlit_app.py
```

---

# 🔄 Workflow

### Candidate

```
Register
      ↓
Complete Profile
      ↓
Upload Resume
      ↓
Resume Analysis
      ↓
ATS Score
      ↓
AI Feedback
      ↓
Job Recommendations
      ↓
Apply to Jobs
```

---

### HR

```
Create Job
      ↓
Receive Applications
      ↓
Rank Candidates
      ↓
Schedule Interview
      ↓
Assign Questions
      ↓
Interview Feedback
      ↓
Hire / Reject
      ↓
Automatic Email
```

---

### Admin

```
Manage Users
      ↓
Manage Jobs
      ↓
Monitor Applications
      ↓
Monitor Interviews
      ↓
View Analytics
```

---

# 🔒 Security

- Password Hashing (bcrypt)
- Environment Variables (.env)
- SMTP Authentication
- Role-Based Authentication
- SQL Parameterized Queries

---

# 📈 Future Improvements

- PostgreSQL Support
- Cloud Storage
- Docker Deployment
- OAuth Login
- Resume Versioning
- AI Interview Evaluation
- LLM-powered Candidate Insights

---

# 👨‍💻 Author

**Meisum Abbas**

BS Computer Science Graduate

AI • Machine Learning • NLP • LLMs • Data Science • AI Automation

---

# 📄 License

This project is developed for educational, portfolio, and demonstration purposes.