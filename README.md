# EduSaathi AI 🎓

### An Intelligent Personalized Learning and Student Assistance Platform Using NLP and Generative AI

EduSaathi AI is an AI-powered student assistance platform designed to make learning easier, smarter, and more accessible. It combines Natural Language Processing (NLP), Retrieval-Augmented Generation (RAG), and Generative AI to help students understand study materials and manage their learning activities.

## 🚀 Key Features

- **AI Tutor Chatbot:** Ask questions and get AI-generated explanations.
- **Chat with PDF:** Upload PDF documents and ask questions about their content.
- **Multilingual Learning:** Supports simple Hinglish explanations.
- **Chat History:** Access previous conversations.
- **AI Quiz System:** Practice questions to improve understanding.
- **Study Planner:** Organize study activities.
- **Learning Analytics:** View learning-related information and progress.
- **User Authentication:** Secure login and registration.

## 🧠 AI and NLP Technologies

- Natural Language Processing (NLP)
- Retrieval-Augmented Generation (RAG)
- Text Embeddings
- Semantic Search
- Vector Similarity Search
- Large Language Models (LLMs)

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| Local AI Model | Ollama, Llama 3.2 |
| Embedding Model | Sentence Transformers |
| Vector Search | FAISS |
| Charts | Recharts |
| API Communication | Axios |

## 🏗️ System Architecture

1. Student interacts with the React frontend.
2. Frontend sends requests to the FastAPI backend.
3. For PDF questions, the system processes document text.
4. Sentence Transformers generate text embeddings.
5. FAISS performs semantic similarity search.
6. Relevant context is sent to the local Llama 3.2 model through Ollama.
7. AI-generated responses are returned to the student.

## 📁 Project Structure

```text
EduSaathi-AI/
│
├── backend/
│   └── app/
│       ├── models/
│       ├── routers/
│       ├── schemas/
│       ├── services/
│       └── main.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── index.html
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/aniketrao1169-lab/EduSaathi-AI.git
cd EduSaathi-AI
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```cmd
venv\Scripts\activate
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

API Documentation: `http://127.0.0.1:8000/docs`

### 3. Local AI Setup

Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running locally.

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## 🎯 Project Objectives

- Provide an intelligent learning assistant for students.
- Make PDF-based learning interactive.
- Use NLP and Generative AI for educational assistance.
- Support personalized and accessible learning experiences.
- Reduce dependency on paid AI services through local AI models.

## 🔮 Future Enhancements

- Advanced personalized learning recommendations.
- AI-powered career guidance.
- More multilingual support.
- Improved learning performance evaluation.
- Advanced student progress reports.

## 👨‍💻 Developer

**Aniket Kumar**

- Branch: Computer Science and Engineering (Artificial Intelligence)
- GitHub: [aniketrao1169-lab](https://github.com/aniketrao1169-lab)

## 📜 License

This project is developed for educational and academic purposes.
