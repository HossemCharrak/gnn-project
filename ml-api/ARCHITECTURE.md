# Production ML API Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT BROWSER                          │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    NEXT.JS FRONTEND (Port 3000)                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  UI Components│  │ API Client   │  │ State Mgmt   │         │
│  │  - Upload    │  │ - Typed      │  │ - React Query│         │
│  │  - Preview   │  │ - Error      │  │ - Loading    │         │
│  │  - Results   │  │ - Retry      │  │ - Cache      │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND (Port 8000)                   │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API LAYER                             │  │
│  │  • CORS Middleware                                       │  │
│  │  • Request Validation (Pydantic)                         │  │
│  │  • Error Handling Middleware                             │  │
│  │  • Logging Middleware                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                             │                                   │
│  ┌──────────────────────────▼───────────────────────────────┐  │
│  │                    ROUTERS                               │  │
│  │  • /health  → Health Check                               │  │
│  │  • /predict → Inference                                  │  │
│  │  • /metrics → Performance Metrics                        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                             │                                   │
│  ┌──────────────────────────▼───────────────────────────────┐  │
│  │                   SERVICES LAYER                         │  │
│  │  • PredictionService (business logic)                    │  │
│  │  • ValidationService (file validation)                   │  │
│  │  • MetricsService (telemetry)                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                             │                                   │
│  ┌──────────────────────────▼───────────────────────────────┐  │
│  │                    MODEL LAYER                           │  │
│  │  • ModelLoader (singleton, lazy init)                    │  │
│  │  • Preprocessor (data transformation)                    │  │
│  │  • InferenceEngine (prediction logic)                    │  │
│  │  • PostProcessor (result formatting)                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  PYTORCH MODEL  │
                    │  (loaded once)  │
                    └─────────────────┘
```

## Design Decisions

### Backend Architecture

**Pattern**: Clean Architecture / Hexagonal Architecture

**Why**:

- **Separation of Concerns**: API, business logic, and ML code are isolated
- **Testability**: Each layer can be unit tested independently
- **Maintainability**: Easy to modify one part without breaking others
- **Scalability**: Can swap out implementations (e.g., switch models) without changing API

**Key Components**:

1. **Routers** (`api/routers/`)
   - Thin layer handling HTTP concerns
   - Input validation via Pydantic
   - Delegates to services

2. **Services** (`services/`)
   - Business logic
   - Orchestrates model calls
   - Handles errors gracefully

3. **Model Layer** (`ml/`)
   - Model lifecycle management
   - Singleton pattern for model instance
   - Thread-safe inference

4. **Schemas** (`schemas/`)
   - Request/response contracts
   - Type safety
   - API documentation (auto-generated)

5. **Config** (`core/config.py`)
   - Environment-based configuration
   - Type-safe settings (Pydantic BaseSettings)
   - Secrets management ready

### Frontend Architecture

**Pattern**: Feature-based Structure

**Why**:

- **Colocation**: Related code stays together
- **Scalability**: Easy to add new features
- **Tree-shaking**: Better bundle optimization
- **Developer Experience**: Clear organization

**Key Components**:

1. **App Router** (`app/`)
   - Server/Client components separation
   - Built-in routing
   - Streaming and Suspense support

2. **Components** (`components/`)
   - Reusable UI elements
   - Presentation logic only
   - Fully typed with TypeScript

3. **API Client** (`lib/api/`)
   - Centralized fetch logic
   - Type-safe requests/responses
   - Error handling
   - Retry logic

4. **Hooks** (`hooks/`)
   - State management
   - Side effects
   - Reusable logic

## Data Flow

### Prediction Request Flow

```
1. User uploads file in Next.js
   ↓
2. Client validates file (size, type)
   ↓
3. FormData sent to FastAPI via POST /predict
   ↓
4. FastAPI middleware: CORS, logging, validation
   ↓
5. Router extracts file, calls service
   ↓
6. Service validates file further
   ↓
7. Service calls ML inference engine
   ↓
8. Preprocessor transforms data
   ↓
9. Model runs inference (cached, singleton)
   ↓
10. Postprocessor formats results
    ↓
11. Service returns response
    ↓
12. Router serializes to JSON
    ↓
13. Client receives response
    ↓
14. UI updates with results
```

## Technology Stack Justification

### Backend: FastAPI

**Why FastAPI over Flask/Django**:

- **Performance**: Built on Starlette/Uvicorn (async)
- **Type Safety**: Pydantic validation
- **Auto Documentation**: OpenAPI/Swagger out-of-the-box
- **Modern Python**: Async/await, type hints
- **Production Ready**: Used by Netflix, Uber, Microsoft

### Frontend: Next.js 14+

**Why Next.js over CRA/Vite**:

- **App Router**: Modern routing with Server Components
- **Performance**: Automatic code splitting, image optimization
- **SEO**: Server-side rendering capabilities
- **Developer Experience**: Fast Refresh, TypeScript support
- **Production**: Used by Twitch, TikTok, Nike

### Communication: REST API

**Why REST over GraphQL/gRPC**:

- **Simplicity**: Easy to debug, well-understood
- **Caching**: HTTP caching works out-of-the-box
- **Tooling**: Universal support
- **File Upload**: Natural fit for multipart/form-data
- **Future**: Can add GraphQL layer later if needed

## Scalability Considerations

### Model Loading Strategy

**Singleton Pattern**:

```python
class ModelManager:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

**Why**:

- Load model once on startup
- Share across all requests
- Thread-safe access
- Reduces memory footprint
- Faster response times

### Async vs Sync

**Async for I/O**:

- Database queries (when added)
- External API calls
- File operations

**Sync for CPU**:

- Model inference (PyTorch is CPU/GPU bound)
- Heavy preprocessing

**Pattern**: Use `run_in_executor` for CPU-bound tasks

## Security Considerations

1. **Input Validation**
   - File size limits
   - File type validation
   - Content inspection (magic bytes)

2. **CORS**
   - Whitelist specific origins
   - Credentials handling
   - Preflight caching

3. **Rate Limiting** (future)
   - Per IP
   - Per API key
   - Sliding window

4. **Authentication** (future)
   - JWT tokens
   - API keys
   - OAuth2

## Monitoring & Observability

1. **Logging**
   - Structured logging (JSON)
   - Log levels (DEBUG, INFO, WARNING, ERROR)
   - Request IDs for tracing

2. **Metrics**
   - Request count
   - Response times
   - Error rates
   - Model inference time

3. **Health Checks**
   - Liveness: Is service running?
   - Readiness: Is model loaded?
   - Dependencies: External services status

## Deployment Architecture

### Development

```
localhost:3000 (Next.js)
localhost:8000 (FastAPI)
```

### Production

```
                    ┌─────────────┐
                    │  CDN/Cache  │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │Load Balancer│
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
   │Frontend │       │Frontend │       │Frontend │
   │Instance │       │Instance │       │Instance │
   └─────────┘       └─────────┘       └─────────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼──────┐
                    │API Gateway  │
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
   │Backend  │       │Backend  │       │Backend  │
   │Instance │       │Instance │       │Instance │
   │(w/ GPU) │       │(w/ GPU) │       │(w/ GPU) │
   └─────────┘       └─────────┘       └─────────┘
```

## Future Enhancements

1. **Message Queue**
   - Celery + Redis
   - Async predictions
   - Job status tracking

2. **Database**
   - PostgreSQL for metadata
   - Store predictions
   - User management

3. **Caching**
   - Redis for response caching
   - Model output memoization

4. **Monitoring**
   - Prometheus metrics
   - Grafana dashboards
   - Sentry error tracking

5. **CI/CD**
   - GitHub Actions
   - Automated testing
   - Deployment pipelines
