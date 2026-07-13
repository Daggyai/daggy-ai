# Daggy AI - Medical Diagnostics Platform

An AI-powered medical diagnostics platform that analyzes medical sounds, provides diagnostic insights, and engages in conversational Q&A to help users understand their health conditions.

## 🎯 Vision

Daggy AI aims to democratize access to medical diagnostics by leveraging:
- **Audio Analysis**: Recognizes respiratory, cardiovascular, and GI sounds
- **LLM-Based AI**: Conversational diagnostic assistant powered by large language models
- **Medical Knowledge Base**: Grounded in publicly available medical data
- **Accessibility**: Easy-to-use web interface for patients and healthcare providers

## ✨ Key Features (Phase 1 MVP)

- 🎤 **Audio Upload & Analysis**: Upload medical sound recordings for analysis
- 🤖 **AI Diagnostics**: Get potential diagnoses based on audio and symptoms
- 💬 **Conversational Q&A**: Ask follow-up questions for clarification and deeper insights
- 📋 **Treatment Recommendations**: Receive suggested next steps and treatments
- 🌐 **Web Interface**: User-friendly dashboard for easy interaction

## 🏗️ Architecture

FastAPI backend + React frontend with audio analysis and LLM-powered diagnostics.

## 🚀 Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React.js
- **Audio Analysis**: Google Cloud Speech-to-Text / AWS Transcribe
- **LLM**: OpenAI GPT-4 / Claude API
- **Database**: PostgreSQL
- **Deployment**: Docker + Cloud

## 📋 Project Structure

```
daggy-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── audio.py
│   │   │   ├── diagnose.py
│   │   │   └── chat.py
│   │   └── models/
│   │       └── schemas.py
│   └── requirements.txt
├── frontend/
└── docs/
```

## 🔧 Getting Started

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

### Access
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📚 Documentation

See docs/ folder for detailed documentation.

## ⚠️ Disclaimer

**This is an experimental platform for educational purposes only.** It is NOT a substitute for professional medical advice. Always consult healthcare professionals.

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ by Daggyai**