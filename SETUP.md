# Setup Guide

## Quick Start (Recommended)

### Using Docker Compose

1. **Copy environment file**
```bash
cp .env.example .env
```

2. **Edit .env and add your API key**
```bash
# Choose one:
OPENAI_API_KEY=sk-your-key-here
# OR
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

3. **Start the application**
```bash
docker-compose up --build
```

4. **Access the app**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

## Manual Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp ../.env.example .env
# Edit .env and add your API keys

# Run server
uvicorn app.main:app --reload
```

Backend will run on http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Run development server
npm run dev
```

Frontend will run on http://localhost:5173

## Testing the Application

1. **Create a topic**: Go to Topics page and create a debate topic
2. **Start debate**: Click "Start Debate" on any topic
3. **Watch live**: The debate will stream in real-time
4. **Vote**: Once complete, vote for the winner

## Troubleshooting

### Backend won't start
- Check Python version (3.11+ required)
- Verify API keys are set in .env
- Ensure port 8000 is not in use

### Frontend won't start
- Check Node version (18+ required)
- Run `npm install` again
- Clear node_modules and reinstall

### WebSocket connection fails
- Ensure backend is running
- Check CORS settings
- Verify WebSocket URL in frontend .env

### LLM API errors
- Verify API key is correct
- Check API rate limits
- Ensure sufficient credits

## Next Steps

1. Create some debate topics
2. Start a debate and watch it unfold
3. Experiment with different topics
4. Try different LLM providers (OpenAI vs Anthropic)
5. Adjust debate parameters in .env

Enjoy the debates! 🎭
