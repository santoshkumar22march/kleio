# Kleio.ai - AI-Powered Household Inventory Management

Kleio.ai is an intelligent household inventory management system designed specifically for Indian families. It helps track groceries, predict when items will run out, generate smart shopping lists, and provides AI-powered recipe suggestions based on available ingredients.

## Features

### Core Features
- 🏠 **Smart Inventory Management**: Track groceries and household items with automatic quantity updates
- 📸 **Receipt Scanning**: Parse grocery receipts using Gemini AI to automatically add items
- 🤖 **AI Recipe Generator**: Get personalized recipe suggestions based on available inventory
- 📊 **Consumption Analytics**: Track usage patterns and predict when items will run out
- 🛒 **Smart Shopping Lists**: AI-generated shopping lists based on consumption patterns
- 📱 **Telegram Bot Integration**: Manage inventory and get recipes via Telegram
- 🍽️ **Recipe History**: Save and organize your favorite recipes
- ⚙️ **User Profiles**: Customize dietary preferences and household settings

### Advanced Features
- 📅 **Expiry Date Tracking**: Monitor item freshness with shelf life estimation
- 🔄 **Pattern Analysis**: Daily automated analysis of consumption patterns
- 🌐 **Multi-language Support**: English, Hindi, Tamil
- 🔒 **Firebase Authentication**: Secure authentication with email/password and Google OAuth
- 📈 **Real-time Dashboard**: Visual insights into inventory status and consumption

## Technology Stack

### Backend
- **Framework**: FastAPI 0.115.0
- **Database**: PostgreSQL (via Neon) with SQLAlchemy 2.0.36
- **Authentication**: Firebase Admin SDK 6.5.0
- **AI/ML**:
  - Google Gemini AI 1.0.0 (receipt parsing & recipe generation)
  - LangChain 0.3.13 & LangGraph 0.2.59 (conversational AI)
- **Background Jobs**: APScheduler 3.10.4
- **Bot**: python-telegram-bot 21.10
- **Testing**: pytest 8.3.3, pytest-asyncio, pytest-cov

### Frontend
- **Framework**: React 18.3.1 with TypeScript 5.8.3
- **Build Tool**: Vite 5.4.19
- **UI Library**: shadcn-ui (Radix UI primitives)
- **Styling**: Tailwind CSS 3.4.17
- **State Management**: TanStack Query 5.90.2
- **Routing**: React Router DOM 6.30.1
- **Forms**: React Hook Form 7.61.1 with Zod validation
- **Charts**: Recharts 2.15.4
- **Authentication**: Firebase 12.3.0

## Project Structure

```
kleio/
├── backend/                 # FastAPI backend
│   ├── agent/              # LangChain agent & tools
│   ├── crud/               # Database operations
│   ├── models/             # SQLAlchemy models
│   ├── routers/            # API endpoints
│   ├── schemas/            # Pydantic schemas
│   ├── utils/              # Utilities (auth, Gemini, retry)
│   ├── tests/              # Backend tests
│   ├── main.py             # FastAPI app entry point
│   ├── telegram_bot.py     # Telegram bot runner
│   ├── config.py           # Settings management
│   └── requirements.txt    # Python dependencies
│
└── frontend/               # React frontend
    ├── src/
    │   ├── components/     # React components
    │   ├── contexts/       # React contexts (Auth)
    │   ├── hooks/          # Custom React hooks
    │   ├── lib/            # Utilities (API, Firebase)
    │   ├── pages/          # Page components
    │   ├── App.tsx         # Main app component
    │   └── main.tsx        # App entry point
    ├── package.json        # Node dependencies
    └── vite.config.ts      # Vite configuration
```

## Getting Started

### Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **PostgreSQL** database (or Neon account)
- **Firebase** project with Auth enabled
- **Google Gemini API** key
- **Telegram Bot** token (optional, for Telegram integration)

### Backend Setup

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the `backend/` directory:
   ```env
   # Database
   DATABASE_URL=postgresql://user:password@host:port/database

   # Firebase Admin SDK
   FIREBASE_PROJECT_ID=your-project-id
   FIREBASE_PRIVATE_KEY_PATH=./serviceAccountKey.json

   # Google Gemini AI
   GEMINI_API_KEY=your-gemini-api-key

   # Telegram Bot (optional)
   TELEGRAM_BOT_TOKEN=your-telegram-bot-token
   TELEGRAM_WEBHOOK_SECRET=your-webhook-secret

   # CORS
   CORS_ORIGINS=http://localhost:5173,http://localhost:3000

   # App Settings
   DEBUG=True
   ENVIRONMENT=development
   ```

5. **Add Firebase service account key**
   - Download your Firebase service account key from Firebase Console
   - Save it as `serviceAccountKey.json` in the `backend/` directory

6. **Run database migrations**
   ```bash
   # Database tables will be created automatically on first run
   # Or use Alembic for migrations:
   alembic upgrade head
   ```

7. **Run the backend server**
   ```bash
   # Development with auto-reload
   python main.py

   # Or with uvicorn directly
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   Backend will be available at `http://localhost:8000`
   API docs at `http://localhost:8000/docs`

8. **Run Telegram bot (optional)**
   ```bash
   python telegram_bot.py
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   Create a `.env` file in the `frontend/` directory:
   ```env
   VITE_API_URL=http://localhost:8000
   VITE_FIREBASE_API_KEY=your-firebase-api-key
   VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
   VITE_FIREBASE_PROJECT_ID=your-project-id
   VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
   VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
   VITE_FIREBASE_APP_ID=1:123456789:web:abc123
   ```

4. **Run the development server**
   ```bash
   npm run dev
   ```

   Frontend will be available at `http://localhost:5173`

5. **Build for production**
   ```bash
   npm run build
   ```

## Running Tests

### Backend Tests
```bash
cd backend
pytest
pytest --cov=. --cov-report=html  # With coverage report
```

### Frontend Tests
```bash
cd frontend
npm test
```

## API Documentation

Once the backend is running, visit:
- **Interactive API docs (Swagger)**: `http://localhost:8000/docs`
- **Alternative API docs (ReDoc)**: `http://localhost:8000/redoc`

### Key Endpoints

#### Authentication
- `POST /api/users/profile` - Create/update user profile
- `GET /api/users/me` - Get current user profile

#### Inventory
- `GET /api/inventory` - List all inventory items
- `POST /api/inventory` - Add new item
- `PUT /api/inventory/{id}` - Update item
- `DELETE /api/inventory/{id}` - Delete item
- `POST /api/inventory/{id}/use` - Mark item as used

#### AI Features
- `POST /api/ai/parse-receipt` - Parse receipt image
- `POST /api/ai/generate-recipe` - Generate recipe from inventory
- `POST /api/ai/confirm-receipt-items` - Confirm and add receipt items

#### Shopping
- `GET /api/shopping/list` - Get smart shopping list
- `POST /api/shopping/analyze` - Trigger pattern analysis

#### Recipes
- `GET /api/recipes` - Get saved recipes
- `POST /api/recipes/{id}/favorite` - Toggle favorite status

#### Chat/Telegram
- `POST /api/chat/message` - Send message to AI assistant
- `POST /api/chat/webhook/telegram` - Telegram bot webhook

## Telegram Bot Setup

1. **Create a bot** with [@BotFather](https://t.me/BotFather) on Telegram
2. **Get the bot token** and add it to your `.env` file
3. **Set webhook** (for production) or **run polling** (for development)

### Webhook Setup (Production)
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://yourdomain.com/api/chat/webhook/telegram",
    "secret_token": "your-webhook-secret"
  }'
```

### Polling (Development)
```bash
python telegram_bot.py
```

## Deployment

### Backend Deployment (Example with Railway/Render)

1. **Prepare for deployment**
   - Ensure all environment variables are set
   - Update `CORS_ORIGINS` with your frontend URL
   - Set `DEBUG=False` in production

2. **Deploy backend**
   ```bash
   # The Procfile or start command should be:
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

3. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

### Frontend Deployment (Example with Vercel/Netlify)

1. **Build the frontend**
   ```bash
   npm run build
   ```

2. **Deploy** the `dist/` directory

3. **Set environment variables** in your hosting platform

### Environment Variables Checklist

#### Backend
- ✅ `DATABASE_URL`
- ✅ `FIREBASE_PROJECT_ID`
- ✅ `FIREBASE_PRIVATE_KEY_PATH` or `FIREBASE_CREDENTIALS` (JSON)
- ✅ `GEMINI_API_KEY`
- ✅ `TELEGRAM_BOT_TOKEN`
- ✅ `TELEGRAM_WEBHOOK_SECRET`
- ✅ `CORS_ORIGINS`
- ✅ `DEBUG=False`
- ✅ `ENVIRONMENT=production`

#### Frontend
- ✅ `VITE_API_URL`
- ✅ `VITE_FIREBASE_API_KEY`
- ✅ `VITE_FIREBASE_AUTH_DOMAIN`
- ✅ `VITE_FIREBASE_PROJECT_ID`
- ✅ `VITE_FIREBASE_STORAGE_BUCKET`
- ✅ `VITE_FIREBASE_MESSAGING_SENDER_ID`
- ✅ `VITE_FIREBASE_APP_ID`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Troubleshooting

### Common Issues

**Backend won't start**
- Check if PostgreSQL is running and accessible
- Verify Firebase service account key is correctly placed
- Ensure all required environment variables are set
- Check Python version (requires 3.11+)

**Frontend won't connect to backend**
- Verify `VITE_API_URL` points to correct backend URL
- Check CORS settings in backend `.env`
- Ensure backend is running and accessible

**Authentication errors**
- Verify Firebase configuration matches in both frontend and backend
- Check if Firebase Auth is enabled in Firebase Console
- Ensure service account key has correct permissions

**Gemini API errors**
- Verify API key is valid and has quota
- Check if Gemini API is enabled in Google Cloud Console
- Ensure you're using the correct model ID

**Database connection errors**
- Check DATABASE_URL format: `postgresql://user:pass@host:port/db`
- Verify database exists and is accessible
- Check if database user has correct permissions

## License

This project is proprietary software. All rights reserved.

## Support

For issues, questions, or contributions, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ for Indian households**
