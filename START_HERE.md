# 🚀 Start Your AI Learning Assistant

## Prerequisites Check

Before running the application, ensure you have:

- ✅ **Python 3.11+** - You have Python 3.14.3 ✓
- ✅ **Node.js 18+** - You have Node.js 22.19.0 ✓
- ✅ **Docker** - You have Docker 28.5.1 ✓
- ⚠️ **Docker Desktop** - Needs to be running
- ⚠️ **MongoDB** - Will be started automatically

---

## 🎯 Recommended: Quick Start with Docker

This is the easiest way to run everything:

### Step 1: Start Docker Desktop
1. Open Docker Desktop application
2. Wait for it to fully start (whale icon in system tray)

### Step 2: Run the Application
```powershell
.\run-docker.ps1
```

This will:
- Start MongoDB database
- Start Redis cache
- Build and start the backend API
- Build and start the frontend
- Open http://localhost in your browser

**First run takes 5-10 minutes to build. Subsequent runs are much faster!**

---

## 🛠️ Alternative: Local Development Setup

If you prefer to run without Docker or want faster development:

### Step 1: Start Docker Desktop
(Still needed for MongoDB)

### Step 2: Setup Dependencies (One Time)
```powershell
.\start-dev.ps1
```

This installs all Python and Node.js dependencies.

### Step 3: Start MongoDB
```powershell
docker run -d -p 27017:27017 --name mongodb mongo:7.0
```

### Step 4: Run the Application
```powershell
.\run-dev.ps1
```

This opens:
- Backend: http://localhost:5000
- Frontend: http://localhost:5173

---

## 📝 What to Do After Starting

1. **Register an Account**
   - Click "Register" on the login page
   - Enter your name, email, and password
   - You'll be automatically logged in

2. **Explore Features**
   - **Dashboard**: See your learning progress
   - **Concept Explorer**: Learn "recursion", "promises", etc.
   - **Code Editor**: Paste code and click "Analyze"
   - **Learning Path**: Generate a personalized roadmap
   - **Tasks**: Create learning goals
   - **Mentor Mode**: Get step-by-step guidance
   - **Snippets**: Save useful code examples

---

## 🔧 Troubleshooting

### "Docker Desktop is not running"
- Open Docker Desktop application
- Wait for the whale icon to appear in system tray
- Try the command again

### "Port already in use"
- **Port 5000**: Another app is using it
  - Find and stop the app, or change backend port in .env
- **Port 27017**: MongoDB already running
  - Good! Just continue
- **Port 5173**: Another Vite server running
  - Stop it or use a different port

### "Cannot connect to MongoDB"
```powershell
# Check if MongoDB is running
docker ps | findstr mongodb

# If not running, start it
docker run -d -p 27017:27017 --name mongodb mongo:7.0

# If container exists but stopped
docker start mongodb
```

### "Module not found" errors
```powershell
# Backend
cd backend
.\venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

---

## 🛑 Stopping the Application

### Docker Method
```powershell
docker-compose down
```

### Local Development Method
- Close the PowerShell windows that opened
- Or press `Ctrl+C` in each terminal

### Stop MongoDB
```powershell
docker stop mongodb
```

---

## 📚 Documentation

- **[Quick Start](QUICKSTART.md)** - Simplified instructions
- **[User Guide](docs/user-guide.md)** - How to use all features
- **[API Docs](docs/api-documentation.md)** - API reference
- **[Deployment](docs/deployment-checklist.md)** - Production deployment

---

## 🆘 Need Help?

1. Check the error message carefully
2. Review the troubleshooting section above
3. Check if Docker Desktop is running
4. Ensure ports 5000, 5173, and 27017 are available
5. Review the logs in the terminal windows

---

## ✨ Ready to Start?

**Easiest way:**
1. Open Docker Desktop
2. Run: `.\run-docker.ps1`
3. Wait for build to complete
4. Browser opens automatically to http://localhost

**Development way:**
1. Open Docker Desktop
2. Run: `.\start-dev.ps1` (first time only)
3. Run: `docker run -d -p 27017:27017 --name mongodb mongo:7.0`
4. Run: `.\run-dev.ps1`
5. Open http://localhost:5173

---

**Happy Learning! 🎓**
