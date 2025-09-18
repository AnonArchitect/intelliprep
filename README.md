# IntelliPrep - AI Interview Coach

IntelliPrep is a local-first, web-based AI interview coach, leveraging a multi agent system, that helps you prepare for job interviews by simulating real interview scenarios and providing constructive feedback based on target job role, company and resume.

## Features

- **User Authentication**: Secure signup and login system
- **Resume Parsing**: Extract skills and experience from PDF, DOCX, and TXT resumes
- **AI Interview Simulation**: Realistic interview questions based on your resume and target role
- **Voice Interaction**: Speak your answers and get them transcribed automatically
- **Performance Feedback**: Receive detailed feedback on your interview performance
- **Downloadable Reports**: Save your interview transcript and feedback for future reference

## Tech Stack

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy ORM with SQLite
- OpenAI API (gpt-3.5-turbo for questions/feedback, Whisper for speech-to-text)
- JWT Authentication

### Frontend
- React 18
- Vite
- React Router
- Zustand for state management
- Axios for API communication

## Installation

### Prerequisites
- Python 3.11+
- Node.js 20.x+
- OpenAI API key

### Backend Setup

1. Clone the repository:
```bash
git clone https://github.com/austenknu/intelliprep.git
cd intelliprep
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install backend dependencies:
```bash
cd backend
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
export OPENAI_API_KEY=your_openai_api_key
export GPT_MODEL=gpt-3.5-turbo  # or another model of your choice
```

5. Run the backend server:
```bash
uvicorn app:app --reload
```

The API will be available at http://localhost:8080

### Frontend Setup

1. Install frontend dependencies:
```bash
cd frontend
npm install
```

2. Run the development server:
```bash
npm run dev
```

The frontend will be available at http://localhost:5173

## Usage

1. Create an account or log in
2. Upload your resume
3. Start a new interview session by specifying:
   - Target role
   - Target company
   - Number of interview rounds
   - Text-to-speech option
4. Answer each question by speaking or typing
5. Receive AI-generated feedback on your performance
6. Download your interview transcript and feedback report

## API Endpoints

### Authentication
- `POST /auth/signup` - Register a new user
- `POST /auth/login` - Authenticate and get JWT token

### Resume Management
- `POST /resume/upload` - Upload and parse a resume
- `GET /resume/{resume_id}` - Get resume details

### Interview
- `POST /interview/start` - Start a new interview session
- `POST /interview/answer` - Submit an answer and get the next question
- `POST /interview/finish` - End the interview and generate feedback

### Audio Processing
- `POST /audio/transcribe` - Transcribe audio to text

### Reports
- `GET /report/{session_id}/transcript` - Download interview transcript
- `GET /report/{session_id}/feedback` - Download interview feedback

## Testing

Run the backend tests:
```bash
cd backend
pytest
```

Run the frontend tests:
```bash
cd frontend
npm test
```

## License

[MIT License](LICENSE)

## Acknowledgements

- OpenAI for GPT and Whisper APIs
- FastAPI and React communities for excellent documentation and tools
