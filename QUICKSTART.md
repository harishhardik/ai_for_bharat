# Quick Start Guide

## Choose Your Method

### Option 1: Docker (Easiest - Recommended)
Everything runs in containers, no local setup needed.

```powershell
.\run-docker.ps1
```

Then open http://localhost in your browser.

---

### Option 2: Local Development
Run on your local machine for faster development.

**Step 1: Setup (one time)**
```powershell
.\start-dev.ps1
```

**Step 2: Start MongoDB**
```powershell
docker run -d -p 27017:27017 --name mongodb mongo:7.0
```

**Step 3: Run the application**
```powershell
.\run-dev.ps1
```

Then open http://localhost:5173 in your browser.

---

## What You'll See

1. **Login/Register Page**: Create an account or log in
2. **Dashboard**: Your learning overview
3. **Concept Explorer**: Learn programming concepts
4. **Code Editor**: Analyze and debug code
5. **Learning Path**: Follow personalized roadmaps
6. **Tasks**: Manage your learning goals
7. **Mentor Mode**: Get step-by-step guidance
8. **Snippets**: Save and organize code examples

---

## Troubleshooting

### MongoDB Connection Error
- Make sure MongoDB is running: `docker ps | findstr mongodb`
- Start MongoDB: `docker run -d -p 27017:27017 --name mongodb mongo:7.0`

### Port Already in Use
- Backend (5000): Stop other apps using port 5000
- Frontend (5173): Stop other Vite servers
- MongoDB (27017): Stop other MongoDB instances

### Docker Issues
- Make sure Docker Desktop is running
- Try: `docker-compose down` then `docker-compose up -d --build`

---

## Stopping the Application

### Docker Method
```powershell
docker-compose down
```

### Local Development Method
- Close the PowerShell windows
- Or press Ctrl+C in each terminal

---

## Next Steps

- Check out the [User Guide](docs/user-guide.md)
- Review [API Documentation](docs/api-documentation.md)
- Read [Deployment Guide](docs/deployment-checklist.md)
