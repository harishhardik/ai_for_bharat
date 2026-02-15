# Project Structure

This document describes the directory structure and organization of the AI Learning Assistant project.

## Directory Layout

```
ai-learning-assistant/
├── backend/                    # Python backend application
│   ├── __init__.py            # Package initialization
│   ├── app.py                 # Flask application factory
│   ├── config.py              # Configuration management
│   ├── database.py            # MongoDB connection utilities
│   └── requirements.txt       # Python dependencies
│
├── frontend/                   # React frontend application
│   ├── src/                   # Source files
│   │   ├── main.jsx          # Application entry point
│   │   ├── App.jsx           # Root component
│   │   ├── App.css           # App styles
│   │   ├── index.css         # Global styles
│   │   └── setupTests.js     # Jest configuration
│   ├── index.html            # HTML template
│   ├── package.json          # Node dependencies
│   ├── vite.config.js        # Vite configuration
│   └── jest.config.js        # Jest configuration
│
├── tests/                      # Test suite
│   ├── unit/                  # Unit tests
│   │   └── test_app.py       # App tests
│   ├── integration/           # Integration tests
│   ├── properties/            # Property-based tests
│   ├── e2e/                   # End-to-end tests
│   ├── __init__.py           # Package initialization
│   └── conftest.py           # Pytest fixtures
│
├── docs/                       # Documentation
│   ├── setup.md               # Setup instructions
│   └── project-structure.md   # This file
│
├── .kiro/                      # Kiro specifications
│   └── specs/                 # Feature specifications
│       └── ai-learning-assistant/
│           ├── requirements.md
│           ├── design.md
│           └── tasks.md
│
├── venv/                       # Python virtual environment
│
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── pytest.ini                 # Pytest configuration
└── README.md                  # Project overview
```

## Backend Structure

### Core Files

- **app.py**: Flask application factory with CORS configuration and health check endpoint
- **config.py**: Configuration classes for different environments (development, testing, production)
- **database.py**: MongoDB connection manager with singleton pattern
- **requirements.txt**: Python package dependencies

### Key Dependencies

- **flask**: Web framework
- **flask-cors**: CORS support
- **pymongo**: MongoDB driver
- **passlib**: Password hashing
- **pyjwt**: JWT token handling
- **pytest**: Testing framework
- **hypothesis**: Property-based testing

## Frontend Structure

### Core Files

- **main.jsx**: React application entry point
- **App.jsx**: Root component with basic UI
- **vite.config.js**: Vite build configuration with proxy setup
- **package.json**: Node dependencies and scripts

### Key Dependencies

- **react**: UI library
- **react-dom**: React DOM rendering
- **react-router-dom**: Routing
- **axios**: HTTP client
- **vite**: Build tool
- **jest**: Testing framework

## Test Structure

### Test Organization

- **unit/**: Unit tests for individual components and functions
- **integration/**: Integration tests for API endpoints and services
- **properties/**: Property-based tests using Hypothesis
- **e2e/**: End-to-end tests for complete user workflows

### Test Configuration

- **conftest.py**: Shared pytest fixtures (app, client, test_db)
- **pytest.ini**: Pytest configuration with markers and options

## Configuration

### Environment Variables

Configuration is managed through environment variables defined in `.env`:

- Flask/API settings
- MongoDB connection
- JWT configuration
- Security settings
- CORS origins
- AI service credentials (for future use)

### Configuration Classes

- **DevelopmentConfig**: Debug mode enabled, local database
- **TestingConfig**: Testing mode, separate test database
- **ProductionConfig**: Production settings, debug disabled

## Development Workflow

1. **Backend Development**:
   - Activate virtual environment: `source venv/bin/activate`
   - Run server: `python backend/app.py`
   - Run tests: `pytest`

2. **Frontend Development**:
   - Navigate to frontend: `cd frontend`
   - Install dependencies: `npm install`
   - Run dev server: `npm run dev`
   - Run tests: `npm test`

3. **Testing**:
   - Backend: `pytest` (from root)
   - Frontend: `npm test` (from frontend/)
   - Coverage: `pytest --cov=backend`

## Next Steps

As development progresses, the structure will expand to include:

- **backend/api/**: API route blueprints
- **backend/services/**: Business logic services
- **backend/models/**: Data models
- **frontend/src/components/**: React components
- **frontend/src/services/**: API client services
- **frontend/src/contexts/**: React contexts for state management

See the implementation tasks in `.kiro/specs/ai-learning-assistant/tasks.md` for the development roadmap.
