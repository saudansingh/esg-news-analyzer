# ESG News Analyzer & Sentiment Tracker

A production-ready web platform that aggregates ESG-related news, performs AI-powered sentiment analysis, and provides comprehensive dashboards for environmental, social, and governance insights.

## 🚀 Features

- **Company Search & News Aggregation**: Search companies and fetch ESG-related news articles
- **AI-Powered Sentiment Analysis**: Real-time sentiment classification with confidence scores
- **ESG Auto-Categorization**: Automatic classification into Environmental, Social, or Governance categories
- **Interactive Dashboard**: Dynamic charts and visualizations with Chart.js
- **AI Summary Generation**: Concise ESG summaries and risk analysis
- **Company Watchlist**: Track multiple companies with alert notifications

## 🏗️ Architecture

```
├── backend/                 # Flask REST API
│   ├── app.py              # Main Flask application
│   ├── models/             # MongoDB models
│   ├── services/           # Business logic & AI services
│   ├── routes/             # API endpoints
│   └── utils/              # Helper functions
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── utils/          # Helper functions
│   └── public/
├── database/               # Database schemas and migrations
└── docs/                   # Documentation
```

## 🛠️ Tech Stack

### Backend
- **Python 3.9+**
- **Flask** - Web framework
- **MongoDB** - Database
- **OpenAI API / Hugging Face** - AI/NLP processing
- **NewsAPI / GNews API** - News aggregation

### Frontend
- **React 18** - UI framework
- **Chart.js** - Data visualization
- **Tailwind CSS** - Styling
- **Axios** - HTTP client

### AI/ML
- **OpenAI GPT-4** - Sentiment analysis and summarization
- **Hugging Face Transformers** - Alternative NLP processing
- **Zero-shot classification** - ESG categorization

## 📋 Prerequisites

- Python 3.9 or higher
- Node.js 16 or higher
- MongoDB (local or cloud)
- API keys for OpenAI and NewsAPI/GNews

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd esg-news-analyzer
```

### 2. Backend Setup

```bash
# Create virtual environment
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 3. Database Setup

```bash
# Start MongoDB (if running locally)
mongod

# The application will automatically create collections on first run
```

### 4. Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 5. Run the Application

```bash
# Terminal 1: Start backend
cd backend
python app.py

# Terminal 2: Start frontend
cd frontend
npm start
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

## 🔧 Configuration

### Environment Variables (.env)

```env
# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# News API Key (choose one)
NEWS_API_KEY=your_news_api_key_here
GNEWS_API_KEY=your_gnews_api_key_here

# MongoDB Connection
MONGODB_URI=mongodb://localhost:27017/esg_analyzer

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your_secret_key_here
```

## 📊 API Endpoints

### Companies
- `GET /api/companies/search` - Search companies
- `GET /api/companies` - Get all companies
- `POST /api/companies/watchlist` - Add to watchlist

### News Articles
- `GET /api/articles` - Get articles for company
- `POST /api/articles/fetch` - Fetch new articles
- `GET /api/articles/:id` - Get article details

### Analysis
- `POST /api/analysis/sentiment` - Analyze sentiment
- `POST /api/analysis/categorize` - Categorize ESG
- `GET /api/analysis/summary/:company` - Get AI summary

### Dashboard
- `GET /api/dashboard/:company` - Get dashboard data
- `GET /api/dashboard/trends` - Get sentiment trends

## 🧠 AI Integration

### Sentiment Analysis
Uses OpenAI GPT-4 to analyze article sentiment with:
- Classification: Positive, Negative, Neutral
- Confidence score: 0-1
- Context-aware analysis

### ESG Categorization
Zero-shot classification using Hugging Face:
- Environmental: Climate, sustainability, pollution
- Social: Labor, community, human rights
- Governance: Ethics, compliance, leadership

### Summary Generation
AI-powered summaries including:
- ESG performance overview
- Risk factors and opportunities
- Trending topics and insights

## 📈 Features in Detail

### News Aggregation
- Real-time news fetching from multiple sources
- Article deduplication and quality filtering
- Full-text content extraction
- Metadata storage (source, date, author)

### Dashboard Visualizations
- **Sentiment Trends**: Line chart showing sentiment over time
- **ESG Distribution**: Pie chart of ESG categories
- **Article Timeline**: Interactive timeline of ESG events
- **Company Comparison**: Side-by-side ESG metrics

### Alert System
- Real-time sentiment alerts
- ESG risk flagging
- Watchlist notifications
- Custom threshold configuration

## 🧪 Testing

```bash
# Backend tests
cd backend
python -m pytest tests/

# Frontend tests
cd frontend
npm test
```

## 📦 Deployment

### Backend (Heroku)
```bash
# Install Heroku CLI
heroku create esg-analyzer-api
heroku config:set OPENAI_API_KEY=your_key
git push heroku main
```

### Frontend (Netlify/Vercel)
```bash
# Build for production
npm run build

# Deploy to Netlify/Vercel
# Follow platform-specific instructions
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Email: support@esganalyzer.com
- Documentation: [docs/](docs/)

## 🔮 Roadmap

- [ ] Real-time news streaming
- [ ] Advanced AI models (fine-tuned BERT)
- [ ] Mobile application
- [ ] API rate limiting and caching
- [ ] Multi-language support
- [ ] Export features (PDF, Excel)
- [ ] Integration with financial data providers
