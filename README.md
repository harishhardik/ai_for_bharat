# AI Learning Assistant

An intelligent learning platform that helps users master programming concepts through personalized explanations, code analysis, and adaptive learning paths.

## Features

### 🎓 Personalized Learning
- **Concept Explorer**: Get AI-powered explanations tailored to your skill level
- **Learning Paths**: Follow customized roadmaps to achieve your goals
- **Progress Tracking**: Monitor your growth with detailed analytics

### 💻 Code Analysis
- **Multi-Language Support**: Python, JavaScript, Java, C++
- **Smart Debugging**: Get plain-English explanations of errors
- **Code Quality**: Receive improvement suggestions and best practices
- **Snippet Library**: Save and organize your code examples

### 🎯 Task Management
- **Learning Tasks**: Create and track your learning objectives
- **Priority System**: Focus on what matters most
- **Due Dates**: Stay on schedule with reminders

### 🎓 Mentor Mode
- **Step-by-Step Guidance**: Break down complex problems
- **Interactive Learning**: Get feedback on your solutions
- **Adaptive Hints**: Receive help when you need it

### 📊 Analytics Dashboard
- **Skill Profiles**: Track proficiency across technologies
- **Activity History**: Review your learning journey
- **Time Tracking**: See how much you've invested

## Tech Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: MongoDB
- **Cache**: Redis (optional)
- **Authentication**: JWT
- **AI Integration**: OpenAI/Anthropic APIs

### Frontend
- **Framework**: React 18
- **Routing**: React Router v6
- **Styling**: CSS3 with responsive design
- **Build Tool**: Vite

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB 7.0+
- Redis 7+ (optional, for caching)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai-learning-assistant
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **Frontend Setup**
```bash
cd frontend
npm install
```

5. **Start MongoDB**
```bash
# Using Docker
docker run -d -p 27017:27017 --name mongodb mongo:7.0

# Or use your local MongoDB installation
```

6. **Run the Application**

Terminal 1 (Backend):
```bash
cd backend
python app.py
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

7. **Access the Application**
- Frontend: http://localhost:5173
- Backend API: http://localhost:5000
- API Docs: See `docs/api-documentation.md`

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services will be available at:
- Frontend: http://localhost
- Backend: http://localhost:5000
- MongoDB: localhost:27017
- Redis: localhost:6379

### Individual Docker Builds

**Backend:**
```bash
docker build -f Dockerfile.backend -t ai-learning-backend .
docker run -p 5000:5000 ai-learning-backend
```

**Frontend:**
```bash
docker build -f Dockerfile.frontend -t ai-learning-frontend .
docker run -p 80:80 ai-learning-frontend
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Database
MONGO_URI=mongodb://localhost:27017/ai_learning_assistant
MONGO_USERNAME=admin
MONGO_PASSWORD=password
MONGO_DATABASE=ai_learning_assistant

# Redis (Optional)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# JWT
JWT_SECRET_KEY=your-jwt-secret-key
JWT_EXPIRATION_HOURS=24

# AI APIs (Optional - for enhanced features)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### API Keys

To enable AI-powered features, you'll need API keys from:
- **OpenAI**: https://platform.openai.com/api-keys
- **Anthropic**: https://console.anthropic.com/

The application works without these keys but with limited AI capabilities.

## Project Structure

```
ai-learning-assistant/
├── backend/
│   ├── api/              # API endpoints
│   ├── models/           # Data models
│   ├── services/         # Business logic
│   ├── utils/            # Utilities
│   ├── app.py           # Flask application
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── context/     # React context
│   │   ├── App.jsx      # Main app component
│   │   └── main.jsx     # Entry point
│   ├── package.json
│   └── vite.config.js
├── docs/
│   ├── api-documentation.md
│   ├── user-guide.md
│   ├── setup.md
│   └── project-structure.md
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

## Documentation

- **[User Guide](docs/user-guide.md)**: Learn how to use all features
- **[API Documentation](docs/api-documentation.md)**: Complete API reference
- **[Setup Guide](docs/setup.md)**: Detailed installation instructions
- **[Project Structure](docs/project-structure.md)**: Architecture overview

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend linting
cd backend
flake8 .

# Frontend linting
cd frontend
npm run lint
```

## Performance

### Caching
- Redis caching for AI responses (optional)
- In-memory fallback if Redis unavailable
- Configurable TTL per cache type

### Rate Limiting
- 100 requests/hour for anonymous users
- 1000 requests/hour for authenticated users
- Configurable per endpoint

### Optimization
- Database indexes on frequently queried fields
- Gzip compression for API responses
- Static asset caching
- Lazy loading for frontend components

## Security

- Password hashing with bcrypt
- JWT token authentication
- CORS protection
- Security headers (CSP, X-Frame-Options, etc.)
- Input validation and sanitization
- Rate limiting
- Error logging without sensitive data

## Troubleshooting

### Common Issues

**MongoDB Connection Failed**
```bash
# Check if MongoDB is running
docker ps | grep mongo

# Check connection string in .env
```

**Frontend Can't Connect to Backend**
```bash
# Verify backend is running on port 5000
curl http://localhost:5000/health

# Check CORS settings in backend/config.py
```

**AI Features Not Working**
```bash
# Verify API keys in .env
# Check API key validity
# Review backend logs for errors
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Your License Here]

## Support

For issues and questions:
- Check the [User Guide](docs/user-guide.md)
- Review [API Documentation](docs/api-documentation.md)
- Open an issue on GitHub

## Roadmap

- [ ] Mobile app (React Native)
- [ ] More programming languages
- [ ] Video tutorials integration
- [ ] Peer learning features
- [ ] Gamification elements
- [ ] Advanced analytics

---

**Built with ❤️ for learners everywhere**
