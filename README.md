# Life Forge AI

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

> **Forge Your Life Apps — From Natural Language to Production**

Life Forge AI is a self-hosted web platform where users describe real-life needs in natural language and get full deployable personal applications generated instantly.

![Dashboard Demo](public/demo-dashboard.png)
![Gallery Demo](public/demo-gallery.gif)

## 🌟 Features

### Core Platform
- **Natural Language App Forge** — Describe your need (e.g., "personal finance tracker with expense categorization, habit streaks, and AI insights") and get a complete Next.js application
- **Multi-Agent Swarm** — Four specialized AI agents work in parallel:
  - **Researcher Agent** — Pulls best practices and design patterns
  - **Coder Agent** — Generates full-stack Next.js apps with charts, auth, notifications
  - **Tester Agent** — Runs E2E tests to validate functionality
  - **Deployer Agent** — Auto-generates Vercel config or local PWA bundle

### Live Preview & Editing
- **Embedded Monaco Editor** — Full VS Code-like editing experience
- **Iframe Preview** — See your generated app live as you edit
- **Real-Time Sync** — Changes in editor reflect instantly in preview

### Real-Life Integrations
- **Finance Templates** — CSV import for expense tracking
- **Habit Builder** — PWA push notifications for streak tracking
- **Productivity Suite** — Calendar sync simulation
- **Local-First** — SQLite database with Ollama fallback for self-hosted AI

### Community
- **Public Gallery** — Browse user-forged life apps
- **One-Click Fork** — Fork any gallery app to your workspace
- **GitHub Export** — Push generated apps directly to GitHub

## 🚀 Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- GitHub OAuth App (for authentication)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/life-forge-ai.git
cd life-forge-ai
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Launch with Docker

```bash
docker-compose up -d
```

### 4. Access the Platform

Open [http://localhost:3000](http://localhost:3000) in your browser.

## 📁 Project Structure

```
life-forge-ai/
├── frontend/                 # Next.js 15 application
│   ├── app/                  # App Router pages
│   ├── components/           # React components
│   ├── lib/                  # Utilities & stores
│   ├── public/               # Static assets & PWA
│   └── ...
├── backend/                  # FastAPI backend
│   ├── agents/               # Multi-agent system
│   ├── api/                  # API routes
│   ├── core/                 # Core functionality
│   └── main.py              # Application entry
├── docker-compose.yml        # Docker orchestration
├── .env.example             # Environment template
└── README.md
```

## 🎯 Tech Stack

### Frontend
- **Next.js 15** — React framework with App Router
- **TypeScript** — Type-safe development
- **Tailwind CSS** — Utility-first styling
- **shadcn/ui** — Beautiful component library
- **Zustand** — Lightweight state management
- **Monaco Editor** — VS Code editor integration
- **PWA** — Progressive Web App support

### Backend
- **FastAPI** — Modern Python web framework
- **SQLAlchemy** — ORM for SQLite/PostgreSQL
- **Pydantic** — Data validation
- **LangChain** — Agent orchestration
- **Ollama** — Local LLM inference

### Infrastructure
- **Docker** — Containerization
- **GitHub Actions** — CI/CD pipelines
- **Supabase** — Optional cloud database

## 🔧 Configuration

### Environment Variables

```env
# App Configuration
NEXT_PUBLIC_APP_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000

# Database
DATABASE_URL=sqlite:///./life_forge.db

# Authentication
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
NEXTAUTH_SECRET=your_nextauth_secret
NEXTAUTH_URL=http://localhost:3000

# AI Configuration (Ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
USE_OLLAMA=true

# Optional: Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key

# Optional: Vercel Deploy
VERCEL_TOKEN=your_vercel_token
```

### GitHub OAuth Setup

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Create a new OAuth App
3. Set callback URL to `http://localhost:3000/api/auth/callback/github`
4. Copy Client ID and Secret to your `.env` file

## 🧪 Testing

```bash
# Run all tests
npm test

# Frontend tests only
npm run test:frontend

# Backend tests only
npm run test:backend

# E2E tests (requires running app)
npm run test:e2e
```

## 🐳 Docker Deployment

```bash
# Build images
npm run docker:build

# Start services
npm run docker:up

# Stop services
npm run docker:down
```

## 📱 PWA Installation

The platform supports offline-first PWA functionality:

1. Open the app in Chrome/Edge
2. Click "Install" in the address bar
3. Use the app like a native desktop application

## 🔒 Security

- All API routes are protected with authentication
- CSRF protection enabled on all mutations
- Rate limiting on API endpoints
- Input sanitization on all user content
- SQL injection prevention via parameterized queries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Next.js](https://nextjs.org/) — The React framework
- [FastAPI](https://fastapi.tiangolo.com/) — The Python web framework
- [shadcn/ui](https://ui.shadcn.com/) — The component library
- [LangChain](https://langchain.com/) — Agent orchestration
- [Ollama](https://ollama.ai/) — Local LLM inference

---

**Built with ❤️ by the Life Forge AI Team**
