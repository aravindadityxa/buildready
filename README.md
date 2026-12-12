# BuildReady

An AI-powered project readiness assistant that analyzes GitHub repositories to help developers prepare their projects for publishing, deployment, and presentation.

## What It Does

BuildReady analyzes your GitHub repository and tells you what's missing before you share it. It checks:

- **README quality** - Are your docs complete? Missing setup instructions?
- **Project structure** - Do you have .gitignore, LICENSE, and other essentials?
- **AI review** - What does your project do? What could be clearer?
- **Deployment check** - Is your deployed URL actually working?
- **Demo script** - Need a 2-minute presentation? Generated automatically.

## Why I Built This

Many developers (myself included) build working projects but struggle with the last 10%: proper documentation, clean structure, and presentation readiness. BuildReady automates that final polish.

## Technology Stack

**Backend**
- FastAPI (Python web framework)
- SQLAlchemy + SQLite (database)
- Google Gemini AI (project analysis)
- HTTPX (async HTTP client)

**Frontend**
- Next.js 14 (React framework)
- TypeScript
- Tailwind CSS + shadcn/ui
- Lucide Icons

## Project Structure

```
buildready/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic validation
│   │   ├── routes/      # API endpoints  
│   │   ├── services/    # Business logic
│   │   └── utils/       # Validators, security
│   └── tests/           # pytest test suite
└── frontend/            # Next.js frontend
    ├── app/            # Pages (App Router)
    ├── components/     # React components
    ├── lib/            # API client, utilities
    └── types/          # TypeScript types
```

## Installation

### Prerequisites

- Python 3.11+ (backend)
- Node.js 18+ (frontend)
- Google Gemini API key (optional - app works without it, just no AI features)

### Quick Start

**1. Clone and setup backend:**

```bash
git clone https://github.com/yourusername/buildready.git
cd buildready/backend

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add GEMINI_API_KEY (optional)

# Start backend
python run.py
```

Backend runs at `http://localhost:8000`

**2. Setup frontend (new terminal):**

```bash
cd buildready/frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local

# Start frontend
npm run dev
```

Frontend runs at `http://localhost:3000`

**3. Test it:**

Open `http://localhost:3000`, enter a public GitHub URL (try `https://github.com/facebook/react`), and click Analyze.

## Environment Variables

### Backend (.env)

```env
GEMINI_API_KEY=your_key_here          # Get from https://makersuite.google.com/app/apikey
GEMINI_MODEL=gemini-1.5-flash
DATABASE_URL=sqlite:///./buildready.db
GITHUB_API_BASE_URL=https://api.github.com
FRONTEND_URL=http://localhost:3000
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Features Without Gemini API Key

You can use most features without a Gemini API key:

- ✅ README analysis  
- ✅ Repository structure checking  
- ✅ Deployment URL verification  
- ✅ Save and view projects  
- ✅ Export reports  
- ❌ AI project review (requires API key)  
- ❌ Demo script generation (requires API key)

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Verbose output
pytest -v

# With coverage
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/test_validators.py
```

The test suite includes:
- `test_validators.py` - URL validation (12+ tests)
- `test_readme_analyzer.py` - README analysis (8+ tests)
- `test_report_service.py` - Report generation (10+ tests)
- `test_deployment_checker.py` - Security checks (6+ tests)
- `test_github_service.py` - GitHub integration (3+ tests)
- `test_api_endpoints.py` - API integration (8+ tests)

### Frontend Build

```bash
cd frontend

# Type check
npm run build

# Lint check
npm run lint
```

## API Documentation

When the backend is running, visit:
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Key Endpoints

- `GET /api/health` - Health check
- `POST /api/analyze` - Analyze repository
- `GET /api/projects` - List all projects
- `GET /api/projects/{id}` - Get project details
- `DELETE /api/projects/{id}` - Delete project
- `POST /api/check-deployment` - Check deployment URL
- `POST /api/generate-demo` - Generate demo script

See the interactive docs for complete API schemas.

## Security Features

- **SSRF Protection** - Blocks requests to private IPs, localhost, and internal networks
- **Input Validation** - All inputs validated with Pydantic
- **Request Timeouts** - 30-second limits on external requests
- **API Keys on Backend** - Never exposed to frontend
- **CORS Configuration** - Restricted to configured frontend URL

## Deployment

### Backend (Render)

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables:
   ```
   GEMINI_API_KEY=your_actual_key
   GEMINI_MODEL=gemini-1.5-flash
   DATABASE_URL=sqlite:///./buildready.db
   GITHUB_API_BASE_URL=https://api.github.com
   FRONTEND_URL=https://your-frontend-url.vercel.app
   ```
6. Deploy and note your backend URL

### Frontend (Vercel)

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "Add New..." → "Project"
3. Import your GitHub repository
4. Configure:
   - **Framework**: Next.js
   - **Root Directory**: `frontend`
5. Add environment variable:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.onrender.com
   ```
6. Deploy and note your frontend URL

**Post-Deployment**: Update backend `FRONTEND_URL` environment variable with your Vercel URL and redeploy for CORS to work.

**Production Tips**:
- Migrate from SQLite to PostgreSQL for production scale
- Enable monitoring and error tracking
- Keep dependencies updated
- Rotate API keys periodically

## Known Limitations

- **Public repositories only** - GitHub authentication not implemented
- **GitHub rate limits** - Unauthenticated API has rate limits (60 requests/hour per IP)
- **SQLite database** - Fine for MVP, but consider PostgreSQL for production scale
- **File size limits** - Files over 1MB are skipped during analysis
- **AI quota** - Gemini API requires valid key with available quota

## Contributing

Contributions welcome! Here's how to get started:

### Quick Start

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/buildready.git`
3. Create a feature branch: `git checkout -b feature/your-feature-name`
4. Make your changes following our coding standards
5. Write tests for new features
6. Ensure all tests pass: `pytest` (backend) and `npm run build` (frontend)
7. Commit with clear messages: `feat(scope): description`
8. Submit a pull request

### Coding Standards

**Backend (Python)**:
- Follow PEP 8 style guide
- Use type hints and docstrings
- Add tests for new functionality
- Keep functions focused and small

**Frontend (TypeScript)**:
- Use TypeScript for type safety
- Follow React best practices
- Use functional components with hooks
- Add proper prop types

### Commit Message Format

```
type(scope): subject

Examples:
feat(analysis): add Python project support
fix(ui): resolve mobile navigation issue
docs(readme): update installation steps
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect differing viewpoints

## Troubleshooting

### Port Already in Use

**Backend (8000):**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

**Frontend (3000):**
```bash
npm run dev -- -p 3001
```

### Module Not Found

**Backend:**
```bash
pip install -r requirements.txt
```

**Frontend:**
```bash
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

```bash
cd backend
rm buildready.db
python run.py  # Recreates database
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Questions?

Open an issue on GitHub.

---

**BuildReady** - Find out what your project is missing before you share it.
