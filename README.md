# 🤖 AI Mock Interview Agent

A production-quality AI-powered mock interview platform built with Streamlit, LangChain, and the xAI Grok API. Practice technical and HR interviews, get instant AI feedback, and generate professional PDF reports.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 AI Questions | Grok API generates real, role-specific interview questions |
| 📝 AI Evaluation | Instant scoring on Technical, Communication, Confidence, Grammar |
| 📊 Dashboard | 9 interactive Plotly charts tracking your performance |
| 📋 PDF Reports | Professional ReportLab PDF with full analysis |
| 🏢 Company Prep | Questions tailored to Google, Amazon, Microsoft, etc. |
| 💬 AI Chat | Conversational interview coach powered by Grok |
| 📄 Resume Analyser | AI-powered ATS score and keyword suggestions |
| 🏆 Leaderboard | Compete with other users and earn achievements |
| 🌓 Dark Theme | Premium glassmorphism UI with animated gradients |
| 🔄 Fallback | Automatically falls back to Gemini if Grok is unavailable |

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/ai-mock-interview-agent.git
cd ai-mock-interview-agent
```

### 2. Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env` and fill in your API keys:

```bash
cp .env .env.local
```

Edit `.env`:
```env
XAI_API_KEY=your_grok_api_key_here
XAI_BASE_URL=https://api.x.ai/v1
GEMINI_API_KEY=your_gemini_api_key_here   # optional fallback
APP_SECRET_KEY=your_secret_key
DATABASE_PATH=company.db
```

Get your Grok API key: https://console.x.ai/

### 5. Run the application

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## 📁 Project Structure

```
AI_Mock_Interview_Agent/
├── app.py                    # Main entry point — login, register, home
├── database.py               # SQLite ORM — all DB operations
├── interview.py              # Question generation via Grok API
├── evaluation.py             # Answer evaluation & report generation
├── prompts.py                # LangChain prompt templates
├── report.py                 # PDF generation with ReportLab
├── charts.py                 # Plotly interactive charts
├── utils.py                  # CSS, UI helpers, utilities
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── .env                      # Environment variables (never commit)
├── company.db                # SQLite database (auto-created)
├── reports/                  # Generated PDF reports
└── pages/
    ├── 1_Dashboard.py        # Performance dashboard with 9 charts
    ├── 2_Profile.py          # Candidate profile & resume upload
    ├── 3_Interview_Selection.py  # Choose type, difficulty, settings
    ├── 4_Interview.py        # Live interview room with timer
    ├── 5_Evaluation.py       # Per-question AI evaluation
    ├── 6_Report.py           # Final report with PDF download
    ├── 7_AI_Chat.py          # AI interview coach chatbot
    ├── 8_Company_Questions.py # Company-specific questions
    ├── 9_History.py          # Interview history & search
    └── 10_Leaderboard.py     # Rankings & achievements
```

---

## 🗄️ Database Schema

```
users          → id, name, email, password, skills, target_role, experience
interviews     → id, user_id, type, difficulty, num_questions, time_limit, status
questions      → id, interview_id, question_text, type, difficulty, order_num
answers        → id, question_id, interview_id, user_id, answer_text, time_taken
scores         → id, interview_id, question_id, user_id, overall/technical/communication scores
reports        → id, interview_id, user_id, strengths, weaknesses, improvement_plan
achievements   → id, user_id, title, description, icon
history        → id, user_id, interview_id, action, timestamp
```

---

## 🤖 AI Model Configuration

The app uses **xAI Grok** as the primary LLM and **Google Gemini** as fallback:

```python
# Primary: Grok (xAI)
model = "grok-beta"
base_url = "https://api.x.ai/v1"

# Fallback: Gemini Pro
model = "gemini-pro"
```

If neither key is configured, the app runs in **Demo Mode** with pre-built question banks.

---

## 📊 Charts & Visualisations

1. 📈 Overall Performance Line Chart
2. 📊 Technical vs HR Bar Chart
3. 🥧 Skill Distribution Pie Chart
4. 🕸️ Radar Chart (5-axis skill map)
5. 📅 Weekly Interview Trend
6. 📉 Score History Line Chart
7. ⏱️ Time Spent Per Interview
8. 🎯 Question Accuracy Donut
9. 🌡️ Performance Heatmap
10. 🎚️ Score Gauge Chart

---

## ☁️ Deployment (Streamlit Cloud)

1. Push to GitHub
2. Go to https://share.streamlit.io
3. Connect your repository
4. Set secrets in the Streamlit Cloud dashboard:
   ```
   XAI_API_KEY = "your_key"
   GEMINI_API_KEY = "your_key"
   APP_SECRET_KEY = "your_key"
   ```
5. Deploy!

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit 1.32 |
| AI/LLM | xAI Grok API (primary), Google Gemini (fallback) |
| Framework | LangChain 0.1 |
| Database | SQLite (via Python sqlite3) |
| Charts | Plotly 5.20 |
| PDF | ReportLab 4.1 |
| Auth | bcrypt |
| Data | Pandas, NumPy |
| Env | python-dotenv |

---

## 📝 License

MIT License — free to use for personal and commercial projects.

---

## 🙏 Credits

Built with ❤️ using Streamlit, LangChain, and xAI Grok API.
