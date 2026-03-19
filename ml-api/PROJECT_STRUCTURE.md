# ML API Production Structure

## Complete Folder Structure

```
ml-api/
├── backend/                          # FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # Application entry point
│   │   │
│   │   ├── api/                      # API layer
│   │   │   ├── __init__.py
│   │   │   ├── dependencies.py       # Dependency injection
│   │   │   └── routers/
│   │   │       ├── __init__.py
│   │   │       ├── health.py         # Health check endpoints
│   │   │       └── prediction.py     # Prediction endpoints
│   │   │
│   │   ├── core/                     # Core functionality
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Configuration management
│   │   │   ├── logging.py            # Logging configuration
│   │   │   └── exceptions.py         # Custom exceptions
│   │   │
│   │   ├── ml/                       # Machine learning layer
│   │   │   ├── __init__.py
│   │   │   ├── loader.py             # Model loader (singleton)
│   │   │   ├── inference.py          # Inference engine
│   │   │   ├── preprocessor.py       # Data preprocessing
│   │   │   └── postprocessor.py      # Result postprocessing
│   │   │
│   │   ├── schemas/                  # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── prediction.py         # Prediction request/response
│   │   │   └── health.py             # Health check schemas
│   │   │
│   │   ├── services/                 # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── prediction.py         # Prediction service
│   │   │   └── validation.py         # File validation service
│   │   │
│   │   └── middleware/               # Custom middleware
│   │       ├── __init__.py
│   │       ├── error_handler.py      # Global error handling
│   │       └── request_logger.py     # Request logging
│   │
│   ├── models/                       # Trained model files
│   │   └── lightgcn_model.pt         # Your trained model
│   │
│   ├── tests/                        # Test suite
│   │   ├── __init__.py
│   │   ├── conftest.py               # Pytest fixtures
│   │   ├── test_api/
│   │   ├── test_services/
│   │   └── test_ml/
│   │
│   ├── .env.example                  # Environment template
│   ├── .dockerignore
│   ├── Dockerfile                    # Multi-stage build
│   ├── requirements.txt              # Python dependencies
│   └── pyproject.toml                # Project metadata
│
├── frontend/                         # Next.js application
│   ├── src/
│   │   ├── app/                      # App Router
│   │   │   ├── layout.tsx            # Root layout
│   │   │   ├── page.tsx              # Home page
│   │   │   ├── globals.css           # Global styles
│   │   │   └── api/                  # API routes (if needed)
│   │   │
│   │   ├── components/               # React components
│   │   │   ├── ui/                   # Reusable UI components
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── LoadingSpinner.tsx
│   │   │   │   └── ErrorMessage.tsx
│   │   │   │
│   │   │   ├── features/             # Feature-specific components
│   │   │   │   ├── FileUploader.tsx  # Drag & drop uploader
│   │   │   │   ├── FilePreview.tsx   # File preview
│   │   │   │   ├── PredictionCard.tsx# Results display
│   │   │   │   └── ConfidenceMeter.tsx
│   │   │   │
│   │   │   └── layout/               # Layout components
│   │   │       ├── Header.tsx
│   │   │       └── Footer.tsx
│   │   │
│   │   ├── lib/                      # Utilities and libraries
│   │   │   ├── api/                  # API client
│   │   │   │   ├── client.ts         # Fetch wrapper
│   │   │   │   ├── endpoints.ts      # API endpoints
│   │   │   │   └── types.ts          # API types
│   │   │   │
│   │   │   ├── utils/                # Helper functions
│   │   │   │   ├── file.ts           # File utilities
│   │   │   │   └── format.ts         # Formatters
│   │   │   │
│   │   │   └── constants.ts          # Constants
│   │   │
│   │   ├── hooks/                    # Custom React hooks
│   │   │   ├── usePrediction.ts      # Prediction hook
│   │   │   ├── useFileUpload.ts      # File upload hook
│   │   │   └── useApi.ts             # Generic API hook
│   │   │
│   │   └── types/                    # TypeScript types
│   │       ├── api.ts                # API types
│   │       └── app.ts                # App-specific types
│   │
│   ├── public/                       # Static assets
│   │   ├── favicon.ico
│   │   └── images/
│   │
│   ├── .env.local.example            # Environment template
│   ├── .eslintrc.json                # ESLint config
│   ├── .dockerignore
│   ├── Dockerfile                    # Multi-stage build
│   ├── next.config.js                # Next.js config
│   ├── package.json                  # Node dependencies
│   ├── tsconfig.json                 # TypeScript config
│   └── tailwind.config.ts            # Tailwind CSS config
│
├── docker-compose.yml                # Orchestration
├── docker-compose.prod.yml           # Production config
├── .gitignore
├── Makefile                          # Common commands
└── README.md                         # Project documentation
```

## Structure Rationale

### Backend (`backend/`)

**Why this structure**:

1. **`app/main.py`**: Single entry point, application factory pattern
2. **`api/`**: API-specific code isolated from business logic
3. **`core/`**: Shared utilities used across the application
4. **`ml/`**: ML code completely separate from web code
5. **`schemas/`**: Contract-first design, type safety
6. **`services/`**: Business logic, testable without HTTP layer
7. **`middleware/`**: Cross-cutting concerns

**Benefits**:

- Easy to test each layer independently
- Can swap ML models without changing API
- Clear boundaries between concerns
- Scalable as project grows

### Frontend (`frontend/`)

**Why this structure**:

1. **`app/`**: Next.js 14 App Router (modern pattern)
2. **`components/ui/`**: Generic, reusable components
3. **`components/features/`**: Feature-specific components
4. **`lib/api/`**: Centralized API logic
5. **`hooks/`**: Reusable stateful logic
6. **`types/`**: TypeScript definitions

**Benefits**:

- Colocation of related code
- Easy to find components
- Type safety throughout
- Optimized bundle splitting
- Testable components

## File Naming Conventions

### Backend

- **Python files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`

### Frontend

- **Components**: `PascalCase.tsx`
- **Utilities**: `camelCase.ts`
- **Types**: `PascalCase` or descriptive names
- **Hooks**: `useCamelCase.ts`

## Module Organization

### Backend Imports

```python
# Standard library
import os
from typing import Optional

# Third-party
from fastapi import FastAPI
from pydantic import BaseModel

# Local
from app.core.config import settings
from app.services.prediction import PredictionService
```

### Frontend Imports

```typescript
// React
import { useState, useEffect } from "react";

// Next.js
import Image from "next/image";
import Link from "next/link";

// Third-party
import { cn } from "@/lib/utils";

// Local
import { Button } from "@/components/ui/Button";
import { usePrediction } from "@/hooks/usePrediction";
```

## Environment Files

### Backend `.env`

```
APP_NAME=ML API
DEBUG=false
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000
MODEL_PATH=./models/lightgcn_model.pt
LOG_LEVEL=INFO
```

### Frontend `.env.local`

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAX_FILE_SIZE=10485760
```

## Configuration Management

- **Backend**: Pydantic BaseSettings (12-factor app)
- **Frontend**: Next.js environment variables
- **Docker**: Environment files per stage
- **Secrets**: Never committed, injected at runtime
