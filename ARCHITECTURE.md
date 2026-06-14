# URL Analyzer SaaS - Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Pages: Home, Dashboard, Admin, Auth                      │  │
│  │ Components: URLAnalyzer, HistoryList, StatsCard         │  │
│  │ Styling: TailwindCSS                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/HTTPS
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Nginx Reverse Proxy                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Rate Limiting: 100 req/min (IP), 1000 req/min (auth)   │  │
│  │ Security Headers: X-Frame-Options, CORS                │  │
│  │ Compression: Gzip                                       │  │
│  │ SSL/TLS Termination (Production)                        │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌─────────────────┐ ┌────────────────┐ ┌──────────────┐
│ FastAPI Backend │ │   PostgreSQL   │ │ Redis Cache  │
│  (Python 3.11) │ │   Database     │ │              │
│                 │ │                │ │              │
│ ┌─────────────┐ │ │ ┌────────────┐ │ │ ┌──────────┐ │
│ │ Auth Routes │ │ │ │ Users      │ │ │ │ Analyses │ │
│ │ URL Routes  │ │ │ │ Analyses   │ │ │ │ Metadata │ │
│ │ History API │ │ │ │ Domains    │ │ │ │ Sessions │ │
│ │ Stats API   │ │ │ │ Audit Logs │ │ │ │          │ │
│ │ Admin API   │ │ │ │            │ │ │ │          │ │
│ └─────────────┘ │ │ └────────────┘ │ │ └──────────┘ │
│                 │ │                │ │              │
│ ┌─────────────┐ │ │ ┌────────────┐ │ │ ┌──────────┐ │
│ │ Middleware  │ │ │ │ Indexes    │ │ │ │ TTL: 1h  │ │
│ │ - Auth      │ │ │ │ Connections│ │ │ │          │ │
│ │ - Rate Limit│ │ │ │            │ │ │ │          │ │
│ │ - Logging   │ │ │ └────────────┘ │ │ └──────────┘ │
│ └─────────────┘ │ │                │ │              │
│                 │ │ ┌────────────┐ │ │              │
│ ┌─────────────┐ │ │ │ Asyncio    │ │ │              │
│ │ Services    │ │ │ │ Connection │ │ │              │
│ │ - URL Analyzer  │ │ │ Pool       │ │ │              │
│ │ - Auth      │ │ │ │            │ │ │              │
│ │ - Redis Cache   │ │ └────────────┘ │ │              │
│ └─────────────┘ │ │                │ │              │
│                 │ │ Replication    │ │              │
│ ┌─────────────┐ │ │ Backup         │ │              │
│ │ Validators  │ │ │ Indexes        │ │              │
│ │ - URL       │ │ │                │ │              │
│ │ - SSRF      │ │ │                │ │              │
│ └─────────────┘ │ │                │ │              │
└─────────────────┘ └────────────────┘ └──────────────┘
```

## Backend Architecture

### Layer 1: API Routes (`app/api/routes/`)

Endpoints organized by domain:
- **auth.py**: Registration, login, token refresh
- **urls.py**: URL analysis, details, deletion
- **history.py**: User analysis history with pagination
- **stats.py**: Personal statistics
- **admin.py**: User management, global stats, audit logs
- **health.py**: Health checks and readiness probes

### Layer 2: Middleware (`app/api/middleware/`)

- **auth.py**: JWT verification, role-based access
- **rate_limit.py**: Redis-backed rate limiting
- **logging.py**: Structured JSON logging with request IDs

### Layer 3: Services (`app/services/`)

Core business logic:
- **url_analyzer.py**: Redirect detection, chain following, SSRF checks
- **auth_service.py**: User registration and authentication
- **security.py**: Password hashing, JWT generation/validation
- **redis_cache.py**: Redis connection management and caching

### Layer 4: Models (`app/models/`)

Database schemas and Pydantic schemas:
- **user.py**: User model with authentication fields
- **url_analysis.py**: URLAnalysis, DomainAnalysis, AuditLog models
- **schemas.py**: Request/response validation schemas

### Layer 5: Database (`app/db/`)

- **database.py**: SQLAlchemy async engine and session management
- **Alembic**: Database migrations

### Layer 6: Utilities (`app/utils/`)

- **validators.py**: URL validation, SSRF protection, domain extraction
- **logger.py**: JSON structured logging

## Frontend Architecture

### Page Structure

- **app/layout.tsx**: Root layout with providers
- **app/page.tsx**: Landing/home page (analysis + history)
- **app/dashboard/page.tsx**: User dashboard with statistics
- **app/admin/page.tsx**: Admin panel (users, stats, logs)
- **app/auth/login/page.tsx**: Login page
- **app/auth/register/page.tsx**: Registration page

### Components

- **URLAnalyzer.tsx**: Main URL input and analysis interface
- **HistoryList.tsx**: Paginated analysis history
- **StatsCard.tsx**: Reusable statistics component
- **AuthForm.tsx**: (Can be extracted for DRY)

### State Management (Zustand)

- **lib/auth.ts**: Authentication state, user info, login/logout
- **lib/hooks.ts**: Custom hooks for data fetching (useUrlAnalysis, useHistory, useStats)

### API Client

- **lib/api.ts**: Axios client with automatic token injection and error handling

## Data Flow

### URL Analysis Flow

```
1. User enters URL in URLAnalyzer component
2. Validates URL format (client-side)
3. POST /api/resolve with URL
4. Backend validates URL again + SSRF check
5. URLAnalyzer service follows redirects
6. Saves analysis to PostgreSQL
7. Updates domain statistics
8. Caches result in Redis (1 hour)
9. Returns analysis to frontend
10. Component displays results
11. User can view history or delete analysis
```

### Authentication Flow

```
1. User registers at /auth/register
2. Frontend sends credentials to POST /api/auth/register
3. Backend creates user (bcrypt password)
4. Generates JWT (access + refresh tokens)
5. Frontend stores access token in localStorage
6. Subsequent requests include Authorization header
7. Middleware verifies JWT signature
8. User state persists until token expires or logout
9. Refresh token can be used to get new access token
```

### Caching Strategy

```
Key Pattern: "url_analysis:{url_hash}"
TTL: 1 hour
Invalidation: On deletion
Hit Rate: High for repeated URLs
Cache Miss: Triggers actual analysis
```

## Security Model

### SSRF Protection

```
1. Validate URL format
2. Parse hostname
3. Check against blocked ranges:
   - 10.0.0.0/8 (Class A private)
   - 172.16.0.0/12 (Class B private)
   - 192.168.0.0/16 (Class C private)
   - 127.0.0.1 (Localhost)
4. Reject if in blocked range
```

### Rate Limiting

```
Per IP:        100 requests/minute (burst: 20)
Authenticated: 1000 requests/minute (burst: 100)
Storage:       Redis with key: "rate_limit:{ip}"
TTL:           1 minute auto-reset
```

### JWT Token Structure

```
Header: {
  "alg": "HS256",
  "typ": "JWT"
}

Payload: {
  "sub": "user_id",
  "exp": 1234567890,
  "iat": 1234567800,
  "type": "access|refresh"  (refresh only)
}

Signature: HMAC-SHA256(base64(header) + "." + base64(payload), SECRET_KEY)
```

## Database Schema

### Users Table
```sql
- id (UUID, PK)
- email (unique)
- username (unique)
- hashed_password
- is_active, is_admin
- created_at, updated_at
- requests_today, last_request_reset
```

### URL_Analyses Table
```sql
- id (UUID, PK)
- user_id (FK to users)
- original_url
- final_url
- status_code
- redirect_chain (JSON)
- redirect_count
- domain (indexed)
- response_time_ms
- is_redirect_chain, is_suspicious
- error_message
- created_at (indexed)
```

### Domain_Analyses Table
```sql
- id (UUID, PK)
- domain (unique, indexed)
- request_count
- last_analyzed, created_at
```

### Audit_Logs Table
```sql
- id (UUID, PK)
- user_id (FK, nullable)
- action
- resource
- details (JSON)
- ip_address
- created_at (indexed)
```

## Deployment Architecture

### Docker Compose Services

1. **postgres:15-alpine**: Primary database
   - Health checks every 10s
   - Persistent volume
   - Auto-restart

2. **redis:7-alpine**: Cache layer
   - Health checks via ping
   - Persistent volume
   - Auto-restart

3. **backend**: FastAPI application
   - Python 3.11 slim
   - Depends on postgres + redis
   - Auto-reload in dev mode
   - Non-root user (appuser)

4. **frontend**: Next.js application
   - Node.js 20 alpine
   - Multi-stage build (builder + runtime)
   - Non-root user
   - Static file optimization

5. **nginx**: Reverse proxy
   - Rate limiting (10 zones)
   - Gzip compression
   - Security headers
   - SSL/TLS ready

### Networking

```
Custom bridge network: app_network
Services communicate via service names:
- backend:8000
- frontend:3000
- postgres:5432
- redis:6379
```

## Performance Considerations

### Database
- Connection pooling (async)
- Indexes on: user_id, domain, created_at
- Query optimization with select()

### Caching
- Redis for frequent analyses
- 1-hour TTL
- Cache hit rate: 60-70% for typical usage

### Frontend
- Code splitting (route-based)
- Image optimization (next/image)
- Static file caching (30 days)
- Gzip compression

### API
- Async request handling
- Gzip compression
- Connection keep-alive
- Buffer optimization

## Monitoring & Logging

### Health Checks
- API: GET /health (returns service status)
- Readiness: GET /ready (orchestration)
- Database: SELECT 1
- Redis: PING

### Structured Logging
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "logger": "app.services.url_analyzer",
  "message": "URL analysis completed",
  "request_id": "uuid",
  "user_id": "user_uuid",
  "duration_ms": 245
}
```

### Metrics (Application-Level)
- Response times per endpoint
- User analyses per day
- Cache hit rate
- Error rates
- Domain frequency

## Scaling Considerations

### Horizontal Scaling
1. Multiple backend instances behind load balancer
2. PostgreSQL read replicas
3. Redis cluster for distributed caching

### Vertical Scaling
1. Increase worker threads
2. Optimize buffer sizes
3. Connection pool tuning

### Database Optimization
1. Partition analyses by date
2. Archive old logs
3. Index optimization
4. Query plan analysis

## Future Enhancements

1. **Analytics Dashboard**: Visualizations for trends
2. **Webhook Integration**: Notify on analysis completion
3. **Bulk Analysis**: Upload CSV files
4. **API Keys**: For programmatic access
5. **Team Management**: Shared workspaces
6. **Advanced Filters**: Saved searches
7. **Export Functionality**: JSON/CSV downloads
8. **Custom Alerts**: Suspicious URL detection
