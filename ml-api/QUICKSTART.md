# Quick Start Guide

Get the ML Inference API running in **5 minutes**.

## Prerequisites

- Docker and Docker Compose installed
- Your trained LightGCN model (`lightgcn_model.pth`)

## Steps

### 1. Navigate to Project

```powershell
cd c:\Users\houss\Desktop\gnn-project\ml-api
```

### 2. Setup Environment

```powershell
# Backend
cd backend
Copy-Item .env.example .env
# Edit .env if needed (defaults work for local development)

# Frontend
cd ..\frontend
Copy-Item .env.example .env.local

cd ..
```

### 3. Add Your Model

```powershell
# Create models directory
mkdir models

# Copy your trained model
Copy-Item path\to\your\lightgcn_model.pth models\
```

### 4. Start Services

```powershell
# Production mode
docker-compose up -d

# OR Development mode (with hot reload)
docker-compose -f docker-compose.dev.yml up
```

### 5. Access Application

- **Frontend**: Open http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Usage

### Get Recommendations

1. Go to http://localhost:3000
2. Click "Recommendations" tab
3. Enter user ID (e.g., `5`)
4. Set number of recommendations (e.g., `10`)
5. Click "Get Recommendations"

### Upload File (Optional)

1. Click "File Upload" tab
2. Drag & drop a file or click to browse
3. View prediction results

## Stop Services

```powershell
docker-compose down
```

## Verify Health

```powershell
# Check backend health
curl http://localhost:8000/health

# Check detailed health
curl http://localhost:8000/health/detailed
```

## Logs

```powershell
# View all logs
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

## Troubleshooting

### Model Not Found

**Error:** `Model file not found`

**Solution:**

```powershell
# Verify model exists
Test-Path .\models\lightgcn_model.pth

# Check MODEL_PATH in .env matches actual path
```

### Port Already in Use

**Error:** `Port 8000 is already allocated`

**Solution:** Edit `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8001:8000" # Change 8000 to 8001
```

### Services Won't Start

**Solution:**

```powershell
# Rebuild images
docker-compose build --no-cache

# Start fresh
docker-compose down -v
docker-compose up -d
```

## Next Steps

- Read [README.md](README.md) for full documentation
- Explore [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for production deployment
- Check [SCALING_GUIDE.md](SCALING_GUIDE.md) for scaling strategies
