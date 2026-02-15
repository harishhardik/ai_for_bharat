# 🚀 RUN THE APPLICATION

## Simplest Way (Recommended)

### 1. Start Docker Desktop
   - Open the Docker Desktop application
   - Wait for it to fully start (whale icon appears in system tray)

### 2. Run this command:
```powershell
.\start.ps1
```

### 3. Wait for setup
   - First time: 2-3 minutes (installs dependencies)
   - After that: 10-15 seconds

### 4. Open your browser
   - Go to: **http://localhost:5173**
   - Or press Enter when prompted

---

## What the Script Does

1. ✓ Checks if Docker is running
2. ✓ Starts MongoDB database
3. ✓ Creates Python virtual environment (first time)
4. ✓ Installs backend dependencies (first time)
5. ✓ Installs frontend dependencies (first time)
6. ✓ Opens 2 new PowerShell windows:
   - Backend server (http://localhost:5000)
   - Frontend server (http://localhost:5173)

---

## Common Errors & Fixes

### ❌ "Docker Desktop is not running"
**Fix:** Open Docker Desktop application and wait for it to start

### ❌ "Port 5000 is already in use"
**Fix:** Another app is using port 5000
```powershell
# Find what's using the port
netstat -ano | findstr :5000

# Kill the process (replace PID with the number from above)
taskkill /PID <PID> /F
```

### ❌ "Port 27017 is already in use"
**Fix:** MongoDB is already running (this is actually OK!)
```powershell
# Check if it's our MongoDB
docker ps | findstr mongodb
```

### ❌ "Cannot find module 'flask'"
**Fix:** Backend dependencies not installed
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### ❌ "npm ERR!" or frontend errors
**Fix:** Frontend dependencies not installed
```powershell
cd frontend
npm install
```

### ❌ Backend window closes immediately
**Fix:** Check for Python errors
```powershell
cd backend
.\venv\Scripts\Activate.ps1
py app.py
# Read the error message
```

---

## Manual Start (If Script Fails)

### Terminal 1 - MongoDB:
```powershell
docker run -d -p 27017:27017 --name mongodb mongo:7.0
```

### Terminal 2 - Backend:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
py app.py
```

### Terminal 3 - Frontend:
```powershell
cd frontend
npm run dev
```

Then open: http://localhost:5173

---

## Stopping the Application

### Easy Way:
- Close the 2 PowerShell windows that opened

### Complete Stop:
```powershell
# Stop MongoDB
docker stop mongodb

# If you want to remove it completely
docker rm mongodb
```

---

## First Time Using the App?

1. **Register an Account**
   - Click "Register"
   - Enter name, email, password
   - Click "Register"

2. **Try These Features:**
   - **Dashboard**: See your progress
   - **Concept Explorer**: Type "recursion" and click "Explain"
   - **Code Editor**: Paste some code and click "Analyze"
   - **Learning Path**: Click "Generate New Path"
   - **Tasks**: Create a learning task
   - **Mentor Mode**: Ask for help with a problem
   - **Snippets**: Save useful code examples

---

## Need More Help?

- **Full Guide**: See [START_HERE.md](START_HERE.md)
- **User Manual**: See [docs/user-guide.md](docs/user-guide.md)
- **API Docs**: See [docs/api-documentation.md](docs/api-documentation.md)

---

## Quick Commands Reference

```powershell
# Start everything
.\start.ps1

# Check if MongoDB is running
docker ps | findstr mongodb

# Start MongoDB manually
docker run -d -p 27017:27017 --name mongodb mongo:7.0

# Stop MongoDB
docker stop mongodb

# View MongoDB logs
docker logs mongodb

# Restart MongoDB
docker restart mongodb
```

---

**Ready? Run: `.\start.ps1`** 🚀
