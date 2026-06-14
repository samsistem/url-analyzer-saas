# URL Analyzer SaaS Platform

Modern, enterprise-grade SaaS platform for analyzing and tracking URL redirections with advanced security features.

## Features

✅ **URL Analysis**
- Detect HTTP/HTTPS redirections
- Follow redirect chains (up to 10 hops)
- Extract final URLs
- Detect redirect codes (301, 302, 307, 308)
- Identify intermediate domains

✅ **Dashboard**
- Modern, responsive design
- Real-time analysis results
- Detailed history with pagination
- Personal statistics
- Search and filter capabilities

✅ **Security**
- SSRF Protection (blocks private IP ranges)
- Input validation and sanitization
- JWT authentication with refresh tokens
- Rate limiting (100 req/min per IP, 1000 req/min authenticated)
- Audit logging
- Password hashing with bcrypt

✅ **Admin Panel**
- User management
- Global statistics
- Audit logs
- Domain analytics
- Suspicious URL detection

✅ **Performance**
- Redis caching for frequent analyses
- Async request handling
- Optimized database queries
- Response time tracking
- Gzip compression

✅ **Infrastructure**
- Docker containerization
- Docker Compose orchestration
- PostgreSQL database
- Redis cache
- Nginx reverse proxy
- Health checks

## Tech Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15+
- **Cache**: Redis 7+
- **Auth**: JWT + AsyncIO
- **ORM**: SQLAlchemy 2.0+
- **Server**: Uvicorn

### Frontend
- **Framework**: Next.js 14+
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **State Management**: Zustand
- **API Client**: Axios
- **Notifications**: React Hot Toast

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Reverse Proxy**: Nginx
- **Database**: PostgreSQL
- **Cache**: Redis

## Prerequisites

- Docker & Docker Compose (latest)
- Git
- Debian 12 (for automatic setup) or equivalent Linux distro

## Quick Start

### Using Installation Script (Debian 12)

```bash
# Clone repository
git clone <repository-url>
cd url-analyzer-saas

# Run installation script
chmod +x scripts/install.sh
sudo scripts/install.sh

# Update environment variables
nano .env

# Start services
docker-compose up -d
```

### Manual Setup

```bash
# Clone repository
git clone <repository-url>
cd url-analyzer-saas

# Create environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local

# Update .env with your values
nano .env

# Build and start services
docker-compose up --build -d

# Wait for services to initialize
sleep 10

# Run database migrations
docker-compose exec backend alembic upgrade head
```

## Configuration

### Backend Environment Variables

```env
# FastAPI
FASTAPI_ENV=production
SECRET_KEY=your-secure-secret-key-here
DEBUG=False

# Database
DATABASE_URL=postgresql://user:password@postgres:5432/url_analyzer

# Redis
REDIS_URL=redis://redis:6379/0
CACHE_TTL=3600

# CORS
CORS_ORIGINS=https://yourdomain.com

# Rate Limiting
RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_MINUTES=1

# Security
SSRF_CHECK_ENABLED=True
BLOCKED_IP_RANGES=10.0.0.0/8,172.16.0.0/12,192.168.0.0/16
```

### Frontend Environment Variables

```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Main Environment File

```env
# Docker
ENVIRONMENT=production
DEBUG=False
NODE_ENV=production

# Database
DB_USER=url_analyzer
DB_PASSWORD=secure_password_here
DB_NAME=url_analyzer

# JWT
SECRET_KEY=your_secret_key_here
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user

### URL Analysis
- `POST /api/resolve` - Analyze URL
- `GET /api/resolve/{id}` - Get analysis details
- `DELETE /api/resolve/{id}` - Delete analysis

### History
- `GET /api/history` - List user analyses
- `GET /api/history/stats` - User statistics

### Statistics
- `GET /api/stats` - Personal statistics

### Admin
- `GET /api/admin/stats` - Global statistics
- `GET /api/admin/users` - List users
- `DELETE /api/admin/users/{id}` - Delete user
- `GET /api/admin/logs` - Audit logs
- `GET /api/admin/domains` - Top domains

### Health
- `GET /health` - Service health status
- `GET /ready` - Readiness check

## Access URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Database**: localhost:5432
- **Redis**: localhost:6379

## Database Migrations

### Create migration
```bash
docker-compose exec backend alembic revision --autogenerate -m "Description"
```

### Apply migrations
```bash
docker-compose exec backend alembic upgrade head
```

### Rollback migration
```bash
docker-compose exec backend alembic downgrade -1
```

## Common Tasks

### View logs
```bash
docker-compose logs -f
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Access database
```bash
docker-compose exec postgres psql -U url_analyzer -d url_analyzer
```

### Access Redis CLI
```bash
docker-compose exec redis redis-cli
```

### Run backend shell
```bash
docker-compose exec backend bash
```

### Rebuild services
```bash
docker-compose down
docker-compose build
docker-compose up -d
```

### Clean everything
```bash
docker-compose down -v
rm -rf postgres_data redis_data
```

## Production Deployment

### SSL/TLS Setup

1. Place certificates in `ssl/` directory:
   - `ssl/cert.pem` - Certificate
   - `ssl/key.pem` - Private key

2. Uncomment SSL section in `nginx.conf`

3. Update domain in Nginx configuration

### Environment Configuration

1. Update `.env`:
   ```env
   ENVIRONMENT=production
   DEBUG=False
   SECRET_KEY=very-secure-random-key
   DATABASE_URL=postgresql://user:password@postgres:5432/url_analyzer
   ```

2. Update `backend/.env`:
   - Set `FASTAPI_ENV=production`
   - Update `CORS_ORIGINS` to your domain
   - Disable `DEBUG`

3. Update `frontend/.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=https://api.yourdomain.com
   ```

### Systemd Service

Create `/etc/systemd/system/url-analyzer.service`:

```ini
[Unit]
Description=URL Analyzer SaaS
After=docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/path/to/url-analyzer
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable url-analyzer
sudo systemctl start url-analyzer
```

## Performance Optimization

### Database
- Indexes on frequently queried columns
- Connection pooling
- Query optimization

### Caching
- Redis for URL analyses
- 1-hour TTL for cached results
- Cache invalidation on analysis deletion

### Frontend
- Image optimization
- Code splitting
- Static file caching (30 days)

### API
- Gzip compression
- Rate limiting
- Async request handling
- Connection pooling

## Security Considerations

1. **SSRF Protection**: Blocks access to private IP ranges
2. **Rate Limiting**: Prevents abuse
3. **Input Validation**: Sanitizes all user inputs
4. **Authentication**: JWT with secure tokens
5. **HTTPS**: Use SSL/TLS in production
6. **Audit Logging**: Track all administrative actions
7. **Password Security**: bcrypt with salt

## Monitoring

### Health Checks
- API: GET `/health` returns service status
- Liveness: GET `/ready` for readiness probe

### Metrics
- Response times tracked per analysis
- User statistics updated in real-time
- Domain analytics aggregated

### Logging
- JSON structured logs
- Audit trail for admin actions
- Error tracking with context

## Development

### Backend Development

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Run tests
pytest

# Format code
black app/
isort app/

# Type checking
mypy app/
```

### Frontend Development

```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev

# Type checking
npm run type-check

# Build for production
npm run build
```

## Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs

# Verify ports are available
lsof -i :8000
lsof -i :3000
lsof -i :5432
```

### Database connection error
```bash
# Check PostgreSQL
docker-compose logs postgres

# Verify credentials in .env
```

### Redis connection error
```bash
# Check Redis
docker-compose logs redis

# Test connection
docker-compose exec redis redis-cli ping
```

### Frontend API calls fail
```bash
# Verify backend is running
curl http://localhost:8000/health

# Check CORS settings in backend/.env
# Check NEXT_PUBLIC_API_URL in frontend/.env.local
```

## Support & Contributing

For issues and contributions, please refer to the project repository.

## License

Proprietary - URL Analyzer SaaS Platform

## Changelog

### v1.0.0 (Initial Release)
- Full URL analysis capabilities
- User authentication and authorization
- Admin dashboard
- Rate limiting and SSRF protection
- Docker containerization
- Comprehensive API documentation
"# url-analyzer-saas" 
"# url-analyzer-saas" 
