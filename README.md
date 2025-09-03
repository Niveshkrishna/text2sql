# Text2SQL Operations Insights - Full-Stack Application

A complete full-stack application that allows users to query operational databases using natural language. The application consists of a React frontend and a FastAPI backend powered by Google Gemini AI.

## 🏗️ Architecture

```
Frontend (React) <-> Backend (FastAPI) <-> Database (SQLite) <-> AI (Google Gemini)
```

- **Frontend**: React application with Tailwind CSS for responsive UI
- **Backend**: FastAPI with LangGraph and LangChain for Text2SQL conversion
- **Database**: SQLite with operational insights schema
- **AI**: Google Gemini 1.5 Flash for natural language processing

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Docker and Docker Compose
- Google Gemini API key

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository (or create the files as provided)
cd text2sql

# Create environment file
cp .env.example .env

# Add your Google Gemini API key to .env
echo "GOOGLE_API_KEY=your_api_key_here" >> .env
```

### 2. Run with Docker Compose

```bash
# Start the full application
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### 3. Manual Setup (Development)

#### Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Set environment variables
export GOOGLE_API_KEY=your_api_key_here
export DATABASE_URL=sqlite:///operations_insights.db

# Run the backend
python main.py
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 🌟 Features

### Frontend Features
- **Intuitive Query Interface**: Natural language input with example queries
- **Real-time Results**: Live display of AI-generated insights
- **Query History**: Track and revisit previous queries
- **Database Schema Viewer**: Explore the database structure
- **Responsive Design**: Works on desktop and mobile devices
- **Error Handling**: Comprehensive error boundaries and user feedback

### Backend Features
- **Text2SQL Conversion**: AI-powered natural language to SQL translation
- **Database Tools**: Schema inspection, query validation, and execution
- **RESTful API**: Clean REST endpoints with automatic documentation
- **Health Monitoring**: Built-in health checks and monitoring
- **Error Handling**: Comprehensive error handling with user-friendly messages

### Database Schema
- **Department**: Business departments (Finance, IT, etc.)
- **Workflow**: Business processes linked to departments
- **AuditLog**: Historical SLA issues and recommendations
- **RoutingGap**: Unresolved operational issues
- **FollowUpAction**: Corrective actions and assignments

## 📊 Example Queries

Try these natural language queries:

- "Which department has the highest unresolved issues?"
- "What open issues exist in procurement?"
- "Show me unresolved issues older than 48 hours"
- "Which workflows had the most audits?"
- "Why did Finance miss SLA in Q1?"
- "What are the critical routing gaps?"
- "Show me all overdue follow-up actions"

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google Gemini API key | Required |
| `DATABASE_URL` | Database connection string | `sqlite:///operations_insights.db` |
| `GEMINI_MODEL` | Gemini model to use | `gemini-1.5-flash` |
| `PORT` | Backend server port | `8000` |
| `HOST` | Backend server host | `0.0.0.0` |
| `REACT_APP_API_BASE_URL` | Backend API URL for frontend | `http://localhost:8000` |

## 🚀 Deployment

### AWS Deployment

#### Option 1: Using the Deployment Script

```bash
# Set required environment variables
export GOOGLE_API_KEY=your_api_key_here
export VPC_ID=vpc-xxxxxxxx
export SUBNET_IDS=subnet-xxxxxxxx,subnet-yyyyyyyy
export AWS_REGION=us-east-1

# Optional: SSL certificate for HTTPS
export CERTIFICATE_ARN=arn:aws:acm:us-east-1:123456789012:certificate/12345678-1234-1234-1234-123456789012

# Run deployment script
chmod +x deploy.sh
./deploy.sh
```

#### Option 2: Manual CloudFormation Deployment

```bash
# Build and push Docker images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Backend
docker build -t text2sql-backend .
docker tag text2sql-backend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/text2sql-backend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/text2sql-backend:latest

# Frontend
docker build -t text2sql-frontend ./frontend
docker tag text2sql-frontend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/text2sql-frontend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/text2sql-frontend:latest

# Deploy CloudFormation stack
aws cloudformation deploy \
  --template-file cloudformation-template.yaml \
  --stack-name text2sql-stack \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    GoogleApiKey=$GOOGLE_API_KEY \
    VpcId=$VPC_ID \
    SubnetIds=$SUBNET_IDS
```

### Other Cloud Providers

#### Google Cloud Platform

```bash
# Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/text2sql-backend .
gcloud builds submit --tag gcr.io/PROJECT_ID/text2sql-frontend ./frontend

# Deploy to Cloud Run
gcloud run deploy text2sql-backend --image gcr.io/PROJECT_ID/text2sql-backend --platform managed
gcloud run deploy text2sql-frontend --image gcr.io/PROJECT_ID/text2sql-frontend --platform managed
```

#### Azure

```bash
# Build and push to Azure Container Registry
az acr build --registry myregistry --image text2sql-backend .
az acr build --registry myregistry --image text2sql-frontend ./frontend

# Deploy to Container Instances
az container create --resource-group myResourceGroup --name text2sql-backend --image myregistry.azurecr.io/text2sql-backend
az container create --resource-group myResourceGroup --name text2sql-frontend --image myregistry.azurecr.io/text2sql-frontend
```

## 🔍 API Documentation

The backend provides a comprehensive REST API:

### Endpoints

- `GET /` - Root endpoint with API information
- `GET /health` - Health check endpoint
- `POST /query` - Submit natural language queries
- `GET /database/info` - Get database schema information
- `GET /examples` - Get example queries
- `GET /docs` - Interactive API documentation (Swagger UI)

### Example API Usage

```bash
# Health check
curl http://localhost:8000/health

# Submit a query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Which department has the highest unresolved issues?"}'

# Get database info
curl http://localhost:8000/database/info
```

## 🧪 Testing

### Backend Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/

# Run with coverage
pytest --cov=. tests/
```

### Frontend Testing

```bash
# Run tests
cd frontend
npm test

# Run tests with coverage
npm test -- --coverage
```

## 🔧 Development

### Backend Development

```bash
# Install in development mode
pip install -e .

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Start development server with hot reload
npm start

# Build for production
npm run build

# Analyze bundle size
npm run build && npx serve -s build
```

## 📝 Project Structure

```
text2sql/
├── README.md
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── main.py                 # FastAPI application
├── agent.py               # Text2SQL agent implementation
├── database.py            # Database management
├── deploy.sh              # AWS deployment script
├── cloudformation-template.yaml
├── frontend/
│   ├── package.json
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js
│       ├── index.js
│       ├── index.css
│       ├── components/
│       │   ├── Header.js
│       │   ├── QueryInterface.js
│       │   ├── ResultsDisplay.js
│       │   ├── DatabaseInfo.js
│       │   └── ErrorBoundary.js
│       └── services/
│           └── apiService.js
└── data/                  # Database files (auto-created)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

1. Check the [API documentation](http://localhost:8000/docs) when running locally
2. Review the example queries in the frontend
3. Check the logs using `docker-compose logs -f`
4. Ensure your Google Gemini API key is valid and has sufficient quota

## 🔒 Security

- API keys are handled securely through environment variables
- CORS is configured for development (configure properly for production)
- Input validation is implemented on both frontend and backend
- SQL injection protection through parameterized queries
- Rate limiting should be added for production use
