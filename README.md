# BuildReady

### Build. Validate. Ship.

**BuildReady is an AI-powered project readiness assistant that helps developers evaluate, improve, and prepare their projects for deployment and presentation.**

It analyzes GitHub repositories, reviews project documentation, identifies missing essentials, and provides actionable recommendations to help developers move from an unfinished repository to a project that is ready to showcase.

<p align="center">
  <a href="https://thebuildready.vercel.app">Live Application</a> •
  <a href="https://github.com/aravindadityxa/buildready">GitHub Repository</a> •
  <a href="https://buildready-nooj.onrender.com/docs">API Documentation</a>
</p>

---

## Overview

Building a project is only part of the development process. Before sharing or deploying it, developers need to ensure that the repository is organized, documentation is complete, essential configuration files are present, and the project can be clearly presented.

BuildReady brings these checks together in one place.

Provide a public GitHub repository URL, and BuildReady analyzes its structure and documentation, highlights potential gaps, and generates recommendations using AI.

## Features

### 1. GitHub Repository Analysis
- Analyze public GitHub repositories using their URLs.
- Retrieve repository metadata and file structure.
- Inspect README documentation and relevant project files.
- Identify missing project essentials.

### 2. README Analysis
- Evaluate README documentation.
- Identify missing sections and incomplete documentation.
- Highlight areas that need improvement.
- Provide actionable documentation recommendations.

### 3. AI-Powered Project Review
- Generate contextual project feedback using Google Gemini.
- Review project organization and documentation.
- Identify improvement opportunities.
- Provide recommendations based on the available repository information.

### 4. Deployment URL Checker
- Validate deployment URLs.
- Perform URL and network safety checks.
- Identify potentially unsafe destinations.

### 5. AI Demo Script Generator
- Generate a structured, approximately two-minute project presentation.
- Organize the script into six sections:
  - Introduction
  - Problem Statement
  - Solution Overview
  - Live Demonstration
  - Technology Implementation
  - Conclusion
- Copy the complete generated script for presentations and project demonstrations.

### 6. Project Management
- Save analyzed project reports.
- View previously generated reports.
- Revisit project analysis results.
- Delete saved projects.

---

## How It Works

```text
Developer
    |
    v
Enter GitHub Repository URL
    |
    v
GitHub Repository Analysis
    |
    v
README & Project Structure Checks
    |
    v
AI-Powered Project Review
    |
    v
Readiness Report
    |
    +----------------------+
    |                      |
    v                      v
Deployment URL Check    Demo Script
    |                      |
    v                      v
Review Recommendations  Copy & Present
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS, shadcn/ui |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| Database | SQLite, SQLAlchemy |
| AI Integration | Google Gemini API |
| Repository Integration | GitHub REST API |
| Deployment | Vercel, Render |

## Architecture

BuildReady follows a frontend-backend architecture.

**Frontend**
- Built using Next.js and TypeScript.
- Provides the user interface for repository analysis and project management.
- Communicates with the backend through REST API requests.

**Backend**
- Built using FastAPI.
- Handles repository analysis, documentation checks, report management, and deployment URL validation.
- Integrates with GitHub and Google Gemini.

**Database**
- Uses SQLite with SQLAlchemy for storing project and report information.

**AI Integration**
- Uses Google Gemini to generate contextual project reviews and presentation scripts.

---

## Getting Started

Follow these steps to run BuildReady locally.

### Prerequisites

Make sure you have the following installed:

- Python 3.11+
- Node.js 20.9+
- npm
- Git
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/aravindadityxa/buildready.git

cd buildready
```

### 2. Configure the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment.

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the backend directory and configure the required environment variables:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
GITHUB_TOKEN=your_github_token
FRONTEND_URL=http://localhost:3000
```

The GitHub token is optional. It provides authenticated API access and helps reduce unauthenticated GitHub API rate-limit issues.

Never commit your `.env` file or expose API keys in the frontend.

Start the backend server:

```bash
python -m uvicorn app.main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Configure the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Open:

`http://localhost:3000`

---

## Environment Variables

### Backend

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model used for AI generation |
| `GITHUB_TOKEN` | Optional GitHub personal access token |
| `FRONTEND_URL` | Frontend origin allowed by CORS |

### Frontend

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend API base URL |

Use your actual deployment configuration when deploying. Keep all private credentials on the backend.

---

## Testing

### Backend Tests

From the backend directory:

```bash
pytest -v
```

### Frontend Checks

From the frontend directory:

```bash
npm run lint
npx tsc --noEmit
npm run build
npm audit
```

These checks help verify code quality, TypeScript correctness, production compilation, and dependency security.

---

## Deployment

BuildReady uses the following deployment setup:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Source Code | GitHub |

### Frontend Deployment
1. Import the GitHub repository into Vercel.
2. Set the project root directory to `frontend`.
3. Configure `NEXT_PUBLIC_API_URL` with the deployed backend URL.
4. Deploy the application.

### Backend Deployment
1. Create a Web Service on Render.
2. Connect the GitHub repository.
3. Set the root directory to `backend`.
4. Configure the build command:

```bash
pip install -r requirements.txt
```

5. Configure the start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

6. Add the required backend environment variables.
7. Set `FRONTEND_URL` to the deployed frontend origin.

**Deployment note:** The current SQLite setup uses local storage. On hosting platforms with ephemeral filesystems, stored reports may not persist across restarts or redeployments. A persistent database is recommended for long-term production use.

---

## Security Considerations

- API credentials are stored on the backend.
- GitHub integration supports authenticated API requests.
- Deployment URL validation includes network safety checks.
- Public repositories are supported by the current MVP.
- Avoid submitting private or confidential source code to external AI services.

---

## Future Improvements

- Persistent database integration.
- Expanded repository analysis and language-specific checks.
- CI/CD and automated test-result integration.
- More deployment platform integrations.
- Customizable project readiness reports.
- Additional AI-powered development recommendations.

---

## Contributing

Contributions, suggestions, and feedback are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Push your branch.
5. Open a Pull Request.

---

## Author

**Aravind Adityaa M**

Computer Science Engineering Student  
GitHub: [@aravindadityxa](https://github.com/aravindadityxa)

---

<p align="center">
  <strong>BuildReady — Build. Validate. Ship.</strong>
  <br/>
  Helping developers turn projects into presentable, deployment-ready work.
</p>