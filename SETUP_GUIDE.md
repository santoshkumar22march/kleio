# Kleio.ai - Comprehensive Setup Guide

This guide provides detailed step-by-step instructions for setting up Kleio.ai from scratch.

## Table of Contents

1. [Prerequisites Setup](#prerequisites-setup)
2. [Firebase Setup](#firebase-setup)
3. [Database Setup](#database-setup)
4. [Google Gemini AI Setup](#google-gemini-ai-setup)
5. [Telegram Bot Setup](#telegram-bot-setup)
6. [Backend Configuration](#backend-configuration)
7. [Frontend Configuration](#frontend-configuration)
8. [Running the Application](#running-the-application)
9. [Testing](#testing)
10. [Deployment](#deployment)

---

## Prerequisites Setup

### 1. Install Python 3.11+

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**macOS (with Homebrew):**
```bash
brew install python@3.11
```

**Windows:**
Download from [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python3 --version  # Should show 3.11 or higher
```

### 2. Install Node.js 18+

**Ubuntu/Debian:**
```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

**macOS (with Homebrew):**
```bash
brew install node@18
```

**Windows:**
Download from [nodejs.org](https://nodejs.org/)

Verify installation:
```bash
node --version  # Should show v18 or higher
npm --version
```

### 3. Install PostgreSQL (Optional - you can use Neon)

**Ubuntu/Debian:**
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS (with Homebrew):**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Windows:**
Download from [postgresql.org](https://www.postgresql.org/download/windows/)

---

## Firebase Setup

### 1. Create a Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Add project"
3. Enter project name: `kleio-ai` (or your preferred name)
4. Disable Google Analytics (optional)
5. Click "Create project"

### 2. Enable Authentication

1. In Firebase Console, go to **Build** > **Authentication**
2. Click "Get started"
3. Enable **Email/Password** sign-in method
4. Enable **Google** sign-in method
   - Add authorized domains if needed

### 3. Get Firebase Configuration

1. Go to **Project Settings** (gear icon)
2. Scroll to "Your apps" section
3. Click the **Web** icon (`</>`)
4. Register your app with nickname `kleio-web`
5. Copy the Firebase configuration object

Example configuration:
```javascript
{
  apiKey: "AIza...abc123",
  authDomain: "kleio-ai.firebaseapp.com",
  projectId: "kleio-ai",
  storageBucket: "kleio-ai.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abc123"
}
```

### 4. Generate Service Account Key (for Backend)

1. Go to **Project Settings** > **Service accounts**
2. Click "Generate new private key"
3. Download the JSON file
4. Rename it to `serviceAccountKey.json`
5. Move it to the `backend/` directory
6. **IMPORTANT**: Add `serviceAccountKey.json` to `.gitignore`

---

## Database Setup

### Option A: Use Neon (Recommended for Development)

1. Go to [Neon](https://neon.tech/)
2. Sign up for a free account
3. Create a new project: `kleio-ai`
4. Copy the connection string
5. It will look like:
   ```
   postgresql://user:pass@ep-xxx-xxx.region.neon.tech/neondb?sslmode=require
   ```

### Option B: Use Local PostgreSQL

1. **Create database and user:**
   ```bash
   sudo -u postgres psql
   ```

2. **In PostgreSQL shell:**
   ```sql
   CREATE DATABASE kleio_db;
   CREATE USER kleio_user WITH PASSWORD 'your_secure_password';
   GRANT ALL PRIVILEGES ON DATABASE kleio_db TO kleio_user;
   \q
   ```

3. **Your connection string will be:**
   ```
   postgresql://kleio_user:your_secure_password@localhost:5432/kleio_db
   ```

### Test Database Connection

```bash
psql "postgresql://user:pass@host:port/database"
# Or
psql -h host -p port -U user -d database
```

---

## Google Gemini AI Setup

### 1. Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Select or create a Google Cloud project
5. Copy the API key (starts with `AIza...`)

### 2. Enable Gemini API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project
3. Go to "APIs & Services" > "Library"
4. Search for "Generative Language API"
5. Click "Enable"

### 3. Set Up Billing (Required for Production)

- Gemini has a free tier with limits
- For production, set up billing in Google Cloud Console
- Monitor usage in the console

---

## Telegram Bot Setup (Optional)

### 1. Create a Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Start a chat and send `/newbot`
3. Follow prompts:
   - Enter bot name: `Kleio Kitchen Assistant`
   - Enter bot username: `kleio_kitchen_bot` (must end with "bot")
4. Copy the bot token (format: `123456789:ABCdef...`)

### 2. Configure Bot Settings

1. Send `/setdescription` to BotFather
2. Description: `AI-powered kitchen inventory management assistant`
3. Send `/setabouttext`
4. About: `Kleio helps you manage your kitchen inventory, get recipe suggestions, and more!`

### 3. Set Bot Commands

Send `/setcommands` to BotFather, then paste:
```
start - Connect your Kleio account
help - Show available commands
```

---

## Backend Configuration

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Create `.env` File

Create `backend/.env` with the following content:

```env
# ============================================
# DATABASE CONFIGURATION
# ============================================
DATABASE_URL=postgresql://user:password@host:port/database

# ============================================
# FIREBASE CONFIGURATION
# ============================================
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_PATH=./serviceAccountKey.json

# ============================================
# GOOGLE GEMINI AI
# ============================================
GEMINI_API_KEY=AIza...your-api-key

# ============================================
# TELEGRAM BOT (Optional)
# ============================================
TELEGRAM_BOT_TOKEN=123456789:ABCdef...
TELEGRAM_WEBHOOK_SECRET=your-random-secret-string

# ============================================
# CORS CONFIGURATION
# ============================================
# Comma-separated list of allowed origins
CORS_ORIGINS=http://localhost:5173,http://localhost:3000,https://yourdomain.com

# ============================================
# APPLICATION SETTINGS
# ============================================
APP_NAME=Kleio.ai
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

# ============================================
# SECURITY (Optional)
# ============================================
# Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=your-secret-key-here
```

### 5. Place Firebase Service Account Key

```bash
# Ensure serviceAccountKey.json is in backend/ directory
ls -la serviceAccountKey.json
```

### 6. Initialize Database

```bash
# Tables will be created automatically on first run
# Or use Alembic for migrations:
alembic upgrade head
```

### 7. Verify Configuration

```bash
python -c "from config import settings; print(settings.database_url)"
```

---

## Frontend Configuration

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Create `.env` File

Create `frontend/.env` with the following content:

```env
# ============================================
# BACKEND API CONFIGURATION
# ============================================
VITE_API_URL=http://localhost:8000

# ============================================
# FIREBASE CONFIGURATION
# ============================================
# Use the values from your Firebase web app configuration
VITE_FIREBASE_API_KEY=AIza...your-firebase-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
VITE_FIREBASE_APP_ID=1:123456789:web:abc123

# ============================================
# OPTIONAL: MEASUREMENT ID (for Analytics)
# ============================================
# VITE_FIREBASE_MEASUREMENT_ID=G-XXXXXXXXXX
```

### 4. Verify Configuration

```bash
npm run build  # Should complete without errors
```

---

## Running the Application

### Start Backend Server

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

Backend will start at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Start Frontend Development Server

```bash
cd frontend
npm run dev
```

Frontend will start at: `http://localhost:5173`

### Start Telegram Bot (Optional)

```bash
cd backend
source venv/bin/activate
python telegram_bot.py
```

---

## Testing

### Backend Tests

```bash
cd backend
source venv/bin/activate
pytest
pytest --cov=. --cov-report=html  # With coverage
```

### Frontend Tests

```bash
cd frontend
npm test
```

---

## Deployment

### Production Environment Variables

#### Backend `.env` (Production)

```env
DATABASE_URL=postgresql://...production-db...
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_PATH=./serviceAccountKey.json
GEMINI_API_KEY=AIza...
TELEGRAM_BOT_TOKEN=123456789:ABCdef...
TELEGRAM_WEBHOOK_SECRET=production-secret
CORS_ORIGINS=https://yourdomain.com
DEBUG=False
ENVIRONMENT=production
```

#### Frontend `.env` (Production)

```env
VITE_API_URL=https://api.yourdomain.com
VITE_FIREBASE_API_KEY=AIza...
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
VITE_FIREBASE_APP_ID=1:123456789:web:abc123
```

### Deployment Platforms

#### Backend Deployment Options
- **Railway**: Easy deployment with PostgreSQL addon
- **Render**: Free tier available, supports background workers
- **Fly.io**: Global deployment, PostgreSQL included
- **AWS/GCP/Azure**: For enterprise deployments

#### Frontend Deployment Options
- **Vercel**: Best for Vite/React apps
- **Netlify**: Easy setup with CI/CD
- **Cloudflare Pages**: Fast global CDN
- **AWS S3 + CloudFront**: For enterprise

### Set Up Telegram Webhook (Production)

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://api.yourdomain.com/api/chat/webhook/telegram",
    "secret_token": "your-webhook-secret",
    "max_connections": 40,
    "allowed_updates": ["message"]
  }'
```

---

## Security Checklist

- [ ] `.env` files added to `.gitignore`
- [ ] `serviceAccountKey.json` added to `.gitignore`
- [ ] `DEBUG=False` in production
- [ ] Strong database password
- [ ] HTTPS enabled for production
- [ ] CORS properly configured
- [ ] Firebase Auth rules configured
- [ ] Database backups enabled
- [ ] API rate limiting configured
- [ ] Environment secrets stored securely
- [ ] Regular dependency updates

---

## Troubleshooting

### Backend Issues

**Import Error: No module named 'xxx'**
```bash
pip install -r requirements.txt --force-reinstall
```

**Database Connection Error**
```bash
# Test connection
psql "$DATABASE_URL"
# Check if database exists
psql "$DATABASE_URL" -c "SELECT 1"
```

**Firebase Auth Error**
```bash
# Verify service account key
python -c "import firebase_admin; firebase_admin.initialize_app()"
```

### Frontend Issues

**Module not found**
```bash
rm -rf node_modules package-lock.json
npm install
```

**API Connection Error**
```bash
# Check if backend is running
curl http://localhost:8000/api/health
```

**Firebase Auth Error**
- Check Firebase config in `.env`
- Verify authorized domains in Firebase Console
- Clear browser cache and localStorage

---

## Next Steps

1. ✅ Complete setup following this guide
2. ✅ Test local development environment
3. ✅ Create test user account
4. ✅ Test all major features
5. ✅ Set up production deployment
6. ✅ Configure monitoring and logging
7. ✅ Set up automated backups
8. ✅ Configure CI/CD pipeline

---

## Support

For detailed API documentation, visit: `http://localhost:8000/docs`

For issues or questions, contact the development team or open an issue on GitHub.

---

**Happy coding! 🚀**
