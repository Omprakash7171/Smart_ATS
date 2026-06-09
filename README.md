# Smart ATS - AI-Powered Applicant Tracking System

A production-ready Applicant Tracking System that uses AI to automatically screen resumes, score candidates, and rank applicants by relevance.

## Features

- **AI Resume Analysis**: Automatically extracts resume content, compares against job descriptions, and generates match scores, skill gaps, and hiring recommendations.
- **Role-Based Access**: Separate portals for recruiters and candidates with tailored dashboards.
- **Job Management**: Create, edit, and manage job postings with required skills tracking.
- **Candidate Applications**: Upload resumes (PDF/DOCX), submit cover letters, and track application status.
- **Analytics Dashboard**: Beautiful charts showing application statistics, score distributions, and hiring pipeline.
- **REST API**: Full REST API with JWT authentication for integrations.
- **Responsive Design**: Modern Bootstrap 5 UI that works on desktop and mobile.

## Tech Stack

- **Backend**: Django 5.1+, Python 3.12+
- **Database**: PostgreSQL (SQLite for development)
- **Frontend**: Bootstrap 5, Chart.js, JavaScript
- **AI**: OpenAI GPT API (with mock mode for development)
- **Infrastructure**: Docker, Docker Compose, Nginx

## Quick Start

### Using Docker (Recommended)

```bash
# Clone and navigate
cd smart_ats

# Copy environment file
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Build and run
docker-compose up -d

# Access the application
open http://localhost:8000
```

### Manual Setup

```bash
# Requirements: Python 3.12+, PostgreSQL

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py init_superuser

# Start development server
python manage.py runserver

# Access the application
open http://localhost:8000
```

## Default Credentials

After running `init_superuser`:
- **Username**: admin
- **Password**: admin123

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG` | Debug mode | `True` |
| `SECRET_KEY` | Django secret key | *(required)* |
| `DATABASE_URL` | Database connection | `sqlite:///db.sqlite3` |
| `OPENAI_API_KEY` | OpenAI API key | *(optional)* |

## Project Structure

```
smart_ats/
├── accounts/          # User management, authentication, profiles
├── ai_engine/         # AI resume analysis service
├── api/               # REST API endpoints
├── applications/      # Job applications and tracking
├── dashboard/         # Recruiter & candidate dashboards
├── jobs/              # Job postings and interviews
├── smart_ats/         # Django project configuration
├── static/            # CSS, JS, images
├── templates/         # Base templates and landing page
├── media/             # Uploaded resumes
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/login/` | Get JWT token |
| GET | `/api/jobs/` | List jobs |
| POST | `/api/jobs/` | Create job |
| GET | `/api/applications/` | List applications |
| POST | `/api/applications/` | Submit application |

Full API documentation available at `/api/docs/` when running.

## AI Analysis

The AI engine:
1. Extracts text from uploaded resumes (PDF/DOCX)
2. Analyzes content against job descriptions
3. Generates match score, skill matching/gaps, strengths/weaknesses
4. Provides hiring recommendation
5. Auto-ranks candidates by score

**OpenAI mode**: Set `OPENAI_API_KEY` in `.env` for GPT-powered analysis.
**Mock mode**: Without the API key, the system uses smart keyword matching.

## License

MIT
