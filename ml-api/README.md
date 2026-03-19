# ML Inference API - Complete Production Web Application

A production-ready web application for serving machine learning models via REST API. Built with **Next.js** (frontend) and **FastAPI** (backend), fully Dockerized.

## 🚀 Features

### Backend (FastAPI)

- **Production-ready architecture** with clean separation of concerns
- **Singleton model loading** with thread-safe initialization
- **Structured logging** (JSON/text formats)
- **Comprehensive error handling** with custom exception hierarchy
- **Input validation** with Pydantic schemas
- **Health checks** and readiness probes for Kubernetes
- **CORS configuration** for cross-origin requests
- **Request/Response logging** with unique request IDs

### Frontend (Next.js 14)

- **Modern App Router** architecture
- **TypeScript** for type safety
- **Tailwind CSS** for responsive design
- **Drag-and-drop file upload** with react-dropzone
- **Type-safe API client** with Axios
- **Custom hooks** for API integration
- **Real-time prediction results** with confidence visualization
- **Recommendation interface** for LightGCN model

### DevOps

- **Docker multi-stage builds** for optimized images
- **Docker Compose** orchestration for both dev and prod
- **Health checks** and automatic restarts
- **Volume mounts** for models and logs
- **Network isolation** between services

## 📁 Project Structure

```
ml-api/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── core/              # Core configuration and utilities
│   │   │   ├── config.py      # Pydantic settings
│   │   │   ├── exceptions.py  # Custom exceptions
│   │   │   └── logging.py     # Structured logging
│   │   ├── ml/                # ML model layer
│   │   │   ├── loader.py      # Singleton model manager
│   │   │   ├── model_architecture.py  # Model definition
│   │   │   ├── preprocessor.py   # Input preprocessing
│   │   │   ├── inference.py   # Inference engine
│   │   │   └── postprocessor.py  # Output formatting
│   │   ├── schemas/           # Pydantic models
│   │   │   ├── prediction.py  # Prediction schemas
│   │   │   └── health.py      # Health check schemas
│   │   ├── services/          # Business logic
│   │   │   ├── prediction.py  # Prediction service
│   │   │   └── validation.py  # Validation service
│   │   ├── routers/           # API endpoints
│   │   │   ├── health.py      # Health endpoints
│   │   │   └── prediction.py  # Prediction endpoints
│   │   ├── middleware/        # Middleware
│   │   │   ├── error_handler.py  # Error handling
│   │   │   └── request_logger.py # Request logging
│   │   └── main.py            # FastAPI application
│   ├── requirements.txt       # Python dependencies
│   ├── requirements-dev.txt   # Dev dependencies
│   ├── Dockerfile             # Backend Docker image
│   ├── .env.example           # Environment template
│   └── .gitignore
│
├── frontend/                   # Next.js frontend
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   │   ├── page.tsx       # Main page
│   │   │   ├── layout.tsx     # Root layout
│   │   │   └── globals.css    # Global styles
│   │   ├── components/        # React components
│   │   │   ├── FileUpload.tsx
│   │   │   ├── PredictionResult.tsx
│   │   │   ├── RecommendationResult.tsx
│   │   │   ├── LoadingSpinner.tsx
│   │   │   └── ErrorAlert.tsx
│   │   ├── hooks/             # Custom React hooks
│   │   │   └── useAPI.ts
│   │   ├── lib/               # Utilities
│   │   │   └── api-client.ts  # Type-safe HTTP client
│   │   └── types/             # TypeScript types
│   │       └── api.ts
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── Dockerfile
│   └── .env.example
│
├── docker-compose.yml          # Production orchestration
├── docker-compose.dev.yml      # Development orchestration
└── README.md                   # This file
```

## 🛠️ Quick Start

### Prerequisites

- **Docker** and **Docker Compose** installed
- Trained model file (`lightgcn_model.pth`)

### Option 1: Docker Compose (Recommended)

1. **Clone/Navigate to the project:**

   ```bash
   cd c:\Users\houss\Desktop\gnn-project\ml-api
   ```

2. **Create environment files:**

   ```bash
   # Backend
   cd backend
   cp .env.example .env
   # Edit .env with your configuration

   # Frontend
   cd ../frontend
   cp .env.example .env.local
   cd ..
   ```

3. **Place your trained model:**

   ```bash
   mkdir models
   # Copy your lightgcn_model.pth to models/
   ```

4. **Start services:**

   ```bash
   # Production
   docker-compose up -d

   # Development (with hot reload)
   docker-compose -f docker-compose.dev.yml up
   ```

5. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Local Development

#### Backend

1. **Setup Python environment:**

   ```bash
   cd backend
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Unix/Mac
   source venv/bin/activate
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**

   ```bash
   cp .env.example .env
   # Edit .env
   ```

4. **Run server:**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

#### Frontend

1. **Install dependencies:**

   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment:**

   ```bash
   cp .env.example .env.local
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```

## 📖 API Documentation

### Health Endpoints

#### `GET /health`

Basic health check.

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "uptime_seconds": 3600.5
}
```

#### `GET /health/detailed`

Detailed health with model and system info.

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "uptime_seconds": 3600.5,
  "model": {
    "loaded": true,
    "device": "cuda:0",
    "model_path": "/app/models/lightgcn_model.pth",
    "load_time_seconds": 2.3
  },
  "system": {
    "cpu_percent": 45.2,
    "memory_percent": 62.8,
    "disk_percent": 70.1
  }
}
```

### Prediction Endpoints

#### `POST /api/v1/predict/file`

Upload file for prediction.

**Request:**

- Content-Type: `multipart/form-data`
- Body: File upload

**Response:**

```json
{
  "prediction": 5,
  "confidence": 0.94,
  "confidence_level": "very_high",
  "inference_time_ms": 23.45,
  "metadata": { "filename": "example.jpg" }
}
```

#### `POST /api/v1/predict/recommend`

Get recommendations for a user.

**Request:**

```json
{
  "user_id": 5,
  "top_k": 10
}
```

**Response:**

```json
{
  "user_id": 5,
  "recommendations": [
    {
      "item_id": 1234,
      "score": 0.856,
      "confidence": 0.923
    }
  ],
  "count": 10,
  "recommendation_quality": "excellent",
  "inference_time_ms": 15.23
}
```

#### `POST /api/v1/predict/recommend/batch`

Batch recommendations for multiple users.

**Request:**

```json
{
  "user_ids": [1, 5, 10],
  "top_k": 10
}
```

## 🔧 Configuration

### Backend Environment Variables

```bash
# Application
APP_NAME="ML Inference API"
VERSION="1.0.0"
ENVIRONMENT="production"  # or "development"
DEBUG=false

# Model
MODEL_PATH="./models/lightgcn_model.pth"
MODEL_NUM_USERS=610
MODEL_NUM_ITEMS=9724
MODEL_EMBEDDING_DIM=64
MODEL_NUM_LAYERS=3
DEVICE="cuda"  # or "cpu"

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# Logging
LOG_LEVEL="INFO"
LOG_FORMAT="json"  # or "text"
```

### Frontend Environment Variables

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🧪 Testing

### Backend Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 📦 Building for Production

### Build Docker Images

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build frontend
```

### Manual Builds

**Backend:**

```bash
cd backend
docker build -t ml-api-backend:latest .
```

**Frontend:**

```bash
cd frontend
docker build -t ml-api-frontend:latest .
```

## 🚀 Deployment

### Docker Compose (Production)

```bash
docker-compose up -d
```

### Kubernetes

Create deployments and services from Docker images:

```yaml
# Example deployment for backend
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ml-api-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ml-api-backend
  template:
    metadata:
      labels:
        app: ml-api-backend
    spec:
      containers:
        - name: backend
          image: ml-api-backend:latest
          ports:
            - containerPort: 8000
          env:
            - name: ENVIRONMENT
              value: "production"
          livenessProbe:
            httpGet:
              path: /liveness
              port: 8000
          readinessProbe:
            httpGet:
              path: /ready
              port: 8000
```

## 📊 Monitoring

### Logging

Logs are structured JSON (production) or text (development):

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "message": "Request completed",
  "request_id": "abc123",
  "path": "/api/v1/predict/recommend",
  "status_code": 200,
  "duration_ms": 15.23
}
```

### Metrics

- Request duration
- Model inference time
- Error rates
- System resources (CPU, memory)

## 🐛 Troubleshooting

### Model Not Loading

- Check `MODEL_PATH` is correct
- Verify model file exists and is readable
- Check logs: `docker-compose logs backend`

### CORS Errors

- Verify `CORS_ORIGINS` includes frontend URL
- Check browser console for specific error

### Port Already in Use

```bash
# Change ports in docker-compose.yml
ports:
  - "8001:8000"  # Backend
  - "3001:3000"  # Frontend
```

## 📝 License

MIT License

## 👥 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 🙏 Acknowledgments

- FastAPI for excellent Python web framework
- Next.js for modern React framework
- PyTorch for ML capabilities
