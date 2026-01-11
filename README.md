# AI Debate Arena 🎭

A real-time web application where two AI agents with distinct personalities debate opposing viewpoints on user-submitted topics. Watch as "The Rationalist" and "The Humanist" engage in structured debates, then vote for the winner!

## 🌟 Features

- **Real-time Debates**: Watch AI agents debate live via WebSocket connections
- **Dual AI Personalities**:
  - **The Rationalist**: Logic-focused, data-driven, analytical approach
  - **The Humanist**: Ethics-aware, human-focused, empathetic reasoning
- **Structured Format**: Opening statements → Arguments → Rebuttals → Closing statements
- **Interactive Voting**: Cast your vote and see real-time results
- **Topic Management**: Browse, search, and create debate topics
- **Debate Archive**: Review past debates and their outcomes
- **Modern UI**: Beautiful, responsive design with dark theme

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI** for async REST API and WebSocket support
- **SQLAlchemy** with async SQLite for data persistence
- **OpenAI Responses API/Anthropic** LLM integration for AI agents
- **Pydantic** for data validation
- **WebSocket Manager** for real-time debate streaming

### Frontend (React + Vite)
- **React 19** with React Router for navigation
- **Axios** for API calls
- **WebSocket** for real-time updates
- **Lucide React** for icons
- **Custom CSS** with modern design system

### Database Schema
- **Topics**: Debate topics with categories
- **Debates**: Debate sessions with status tracking
- **DebateMessages**: Individual arguments and statements
- **Votes**: User votes for debate winners

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API key or Anthropic API key

### Installation

1. **Clone the repository**
```bash
cd ai-debate-arena
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

3. **Start with Docker Compose**
```bash
docker-compose up --build
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🛠️ Development Setup

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp ../.env.example .env
# Add your API keys to .env

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Set up environment
cp .env.example .env

# Run development server
npm run dev
```

The frontend will be available at http://localhost:5173

## 📝 Environment Variables

### Backend (.env)
```env
# LLM API Keys (choose one or both)
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# LLM Configuration
LLM_PROVIDER=openai  # or anthropic
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.7
MAX_TOKENS=500

# Database
DATABASE_URL=sqlite+aiosqlite:///./debates.db

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Debate Configuration
MAX_DEBATE_ROUNDS=5
OPENING_STATEMENT_MAX_TOKENS=150
CLOSING_STATEMENT_MAX_TOKENS=150
ARGUMENT_MAX_TOKENS=200
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=localhost:8000
```

## 🎮 How to Use

1. **Browse Topics**: Visit the Topics page to see available debate topics
2. **Create Topic**: Click "Create Topic" to submit your own debate question
3. **Start Debate**: Select a topic and click "Start Debate"
4. **Watch Live**: The debate unfolds in real-time with structured rounds
5. **Vote**: Once complete, vote for the most persuasive argument
6. **View Archive**: Browse past debates and their results

## 🏛️ Debate Structure

Each debate follows this format:

1. **Opening Statements** (150 tokens each)
   - Both agents present their initial position

2. **Main Arguments** (5 rounds, 200 tokens each)
   - Back-and-forth argumentation
   - Each agent responds to opponent's points

3. **Rebuttal Round** (200 tokens each)
   - Direct response to opponent's strongest argument

4. **Closing Statements** (150 tokens each)
   - Final summary and persuasive appeal

5. **Voting & Results**
   - Audience votes for the winner
   - Real-time vote tallying

## 🤖 AI Agent Personalities

### The Rationalist (Agent A)
- **Approach**: Logic, data, and analytical reasoning
- **Strengths**: Empirical evidence, structured arguments
- **Style**: Calm, methodical, fact-based
- **Position**: Typically argues FOR the topic

### The Humanist (Agent B)
- **Approach**: Ethics, human impact, real-world consequences
- **Strengths**: Emotional intelligence, diverse perspectives
- **Style**: Empathetic, values-driven, practical
- **Position**: Typically argues AGAINST the topic

## 📊 API Endpoints

### Topics
- `POST /api/topics` - Create new topic
- `GET /api/topics` - List all topics
- `GET /api/topics/{id}` - Get topic details

### Debates
- `POST /api/debates` - Create debate
- `POST /api/debates/{id}/start` - Start debate
- `GET /api/debates` - List debates
- `GET /api/debates/{id}` - Get debate details
- `POST /api/debates/{id}/vote` - Cast vote
- `GET /api/debates/{id}/results` - Get vote results
- `WS /api/debates/ws/{id}` - WebSocket for live debate

## 🎨 Tech Stack

**Backend:**
- FastAPI 0.109.0
- SQLAlchemy 2.0.25 (async)
- OpenAI 1.10.0
- Anthropic 0.18.0
- Uvicorn 0.27.0
- WebSockets 12.0

**Frontend:**
- React 19.2.0
- React Router DOM 6.21.1
- Axios 1.6.5
- Lucide React 0.309.0
- Vite 7.2.5

## 🔧 Configuration

### Debate Parameters
Adjust these in `.env`:
- `MAX_DEBATE_ROUNDS`: Number of argument rounds (default: 5)
- `OPENING_STATEMENT_MAX_TOKENS`: Length of opening statements (default: 150)
- `CLOSING_STATEMENT_MAX_TOKENS`: Length of closing statements (default: 150)
- `ARGUMENT_MAX_TOKENS`: Length of each argument (default: 200)

### LLM Settings
- `LLM_PROVIDER`: Choose between `openai` or `anthropic`
- `LLM_MODEL`: Specify model (e.g., `gpt-4o-mini`, `gpt-4o`, `claude-3-opus-20240229`)
- `LLM_TEMPERATURE`: Control randomness (0.0-1.0, default: 0.7)
- **Note**: OpenAI integration uses the Responses API for structured debate generation

## 🐛 Troubleshooting

**WebSocket connection fails:**
- Ensure backend is running on port 8000
- Check CORS settings in backend `.env`
- Verify `VITE_WS_URL` in frontend `.env`

**LLM API errors:**
- Verify API keys are correctly set
- Check API rate limits
- Ensure sufficient API credits

**Database errors:**
- Delete `debates.db` and restart to reset database
- Check file permissions in backend directory

## 📦 Project Structure

```
ai-debate-arena/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── topics.py
│   │   │   └── debates.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── llm_client.py
│   │   ├── debate_engine.py
│   │   ├── websocket_manager.py
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   └── Header.css
│   │   ├── pages/
│   │   │   ├── Home.jsx
│   │   │   ├── TopicSelection.jsx
│   │   │   ├── DebateArena.jsx
│   │   │   └── DebateArchive.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── hooks/
│   │   │   └── useWebSocket.js
│   │   ├── App.jsx
│   │   └── index.css
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🚀 Deployment

### Docker Production Build

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Environment-specific Deployment

For production, update:
1. Set `DEBUG=False` in backend `.env`
2. Use PostgreSQL instead of SQLite
3. Configure proper CORS origins
4. Set up SSL/TLS certificates
5. Use production-grade WSGI server

## 🤝 Contributing

This is a learning project. Feel free to fork and experiment!

## 📄 License

MIT License - feel free to use this project for learning and experimentation.

## 🎯 Future Enhancements

- [ ] User authentication and profiles
- [ ] Custom AI personality creation
- [ ] Audience questions during debates
- [ ] Debate analytics and metrics
- [ ] Multi-language support
- [ ] Voice synthesis for audio debates
- [ ] Social media sharing
- [ ] Debate tournaments and rankings

## 📧 Contact

Built as part of the "2 projects per week" challenge.

---

**Enjoy watching AI agents debate! 🎭**
