# Setup Guide

This guide provides detailed instructions for setting up the AI Learning Assistant development environment.

## System Requirements

- **Operating System**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python**: 3.9 or higher
- **Node.js**: 18.0 or higher
- **MongoDB**: 6.0 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk Space**: 2GB free space

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-learning-assistant
```

### 2. MongoDB Setup

#### Option A: Local Installation

**macOS (using Homebrew):**
```bash
brew tap mongodb/brew
brew install mongodb-community@6.0
brew services start mongodb-community@6.0
```

**Ubuntu/Debian:**
```bash
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

**Windows:**
Download and install from [MongoDB Download Center](https://www.mongodb.com/try/download/community)

#### Option B: MongoDB Atlas (Cloud)

1. Create a free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a new cluster
3. Get your connection string
4. Update `MONGODB_URI` in `.env`

### 3. Backend Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Copy environment configuration
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor
```

### 4. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Return to root directory
cd ..
```

### 5. Verify Installation

Test backend:
```bash
python backend/app.py
# Should see: Running on http://0.0.0.0:5000
```

Test frontend (in a new terminal):
```bash
cd frontend
npm run dev
# Should see: Local: http://localhost:3000
```

### 6. Run Tests

Backend tests:
```bash
pytest
# Should see all tests passing
```

Frontend tests:
```bash
cd frontend
npm test
# Should see all tests passing
```

## Troubleshooting

### MongoDB Connection Issues

**Error**: `pymongo.errors.ServerSelectionTimeoutError`

**Solution**:
- Verify MongoDB is running: `mongosh` (should connect)
- Check `MONGODB_URI` in `.env`
- Ensure no firewall blocking port 27017

### Python Virtual Environment Issues

**Error**: `command not found: python`

**Solution**:
- Try `python3` instead of `python`
- Ensure Python is in your PATH

### Node/npm Issues

**Error**: `npm: command not found`

**Solution**:
- Install Node.js from [nodejs.org](https://nodejs.org/)
- Verify installation: `node --version`

### Port Already in Use

**Error**: `Address already in use`

**Solution**:
```bash
# Find process using port 5000 (backend)
lsof -i :5000
kill -9 <PID>

# Find process using port 3000 (frontend)
lsof -i :3000
kill -9 <PID>
```

## Next Steps

After successful setup:

1. Review the [API Documentation](api.md)
2. Explore the [Architecture Guide](architecture.md)
3. Check out [Development Guidelines](development.md)
4. Start with Task 2 in the implementation plan

## Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `FLASK_ENV` | Environment mode | `development` | No |
| `SECRET_KEY` | Flask secret key | - | Yes |
| `MONGODB_URI` | MongoDB connection string | `mongodb://localhost:27017/` | Yes |
| `MONGODB_DB_NAME` | Database name | `ai_learning_assistant` | Yes |
| `JWT_SECRET_KEY` | JWT signing key | - | Yes |
| `CORS_ORIGINS` | Allowed origins | `http://localhost:3000` | Yes |

## Support

If you encounter issues not covered here, please:
1. Check the main README.md
2. Review error logs in detail
3. Consult the project specifications in `.kiro/specs/`
