# Quick Start Guide

## Prerequisites

- Docker Desktop (with Docker Compose)
- Git
- A terminal/command prompt

## Installation (5 minutes)

### Option 1: Automated Installation (Linux/Mac/WSL)

```bash
git clone <repository-url>
cd url-analyzer-saas
chmod +x scripts/install.sh
./scripts/install.sh
```

### Option 2: Manual Installation (Any OS)

```bash
# Clone repo
git clone <repository-url>
cd url-analyzer-saas

# Create .env file
cp .env.example .env

# Create backend config
cp backend/.env.example backend/.env

# Create frontend config
cp frontend/.env.local.example frontend/.env.local

# Build and start
docker-compose up --build -d

# Wait 30 seconds for services to initialize
sleep 30

# View logs to confirm everything started
docker-compose logs
```

## First Run

### 1. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API Docs**: http://localhost:8000/docs
- **Backend ReDoc**: http://localhost:8000/redoc

### 2. Create Your First Account

1. Navigate to http://localhost:3000
2. Click "Create Account"
3. Enter:
   - Email: `test@example.com`
   - Username: `testuser`
   - Password: `securepassword123`
4. Click "Create Account"

### 3. Test URL Analysis

1. Go back to home page
2. Enter a URL: `https://github.com`
3. Click "Analyze URL"
4. View results with redirect chain

### 4. Create Admin User (Optional)

For admin panel access, connect to the database and promote your user:

```bash
# Access database
docker-compose exec postgres psql -U url_analyzer -d url_analyzer

# In PostgreSQL:
UPDATE users SET is_admin = true WHERE email = 'test@example.com';
```

Then visit http://localhost:3000/admin

## Common Tasks

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Restart Services

```bash
docker-compose restart

# Or restart specific service
docker-compose restart backend
```

### Stop Everything

```bash
docker-compose down

# Remove volumes too (delete data)
docker-compose down -v
```

### Access Database

```bash
docker-compose exec postgres psql -U url_analyzer -d url_analyzer
```

### Use Makefile (Shortcut)

```bash
make help         # Show all commands
make up           # Start services
make down         # Stop services
make logs         # View logs
make db-shell     # Open database
make restart      # Restart services
```

## Configuration

### Change Passwords

Edit `.env` before running `docker-compose up`:

```env
DB_USER=custom_user
DB_PASSWORD=your_new_password_here
SECRET_KEY=your_very_secret_key_here
```

### Change Ports

Edit `docker-compose.yml` ports section:

```yaml
backend:
  ports:
    - "8001:8000"  # Access at :8001 instead of :8000

frontend:
  ports:
    - "3001:3000"  # Access at :3001 instead of :3000
```

### Enable SSL/TLS

1. Place certificates in `ssl/` directory:
   - `ssl/cert.pem`
   - `ssl/key.pem`

2. Uncomment SSL section in `nginx.conf`

3. Restart: `docker-compose restart nginx`

## Testing the API

### Using Curl

```bash
# Register user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"pass123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"pass123"}'

# Analyze URL (replace TOKEN with actual access_token)
curl -X POST http://localhost:8000/api/resolve \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://github.com"}'
```

### Using Swagger UI

1. Go to http://localhost:8000/docs
2. Click "Authorize" button
3. Paste your access token
4. Try endpoints from UI

## Troubleshooting

### Services won't start

```bash
# Check what's using the ports
lsof -i :8000
lsof -i :3000
lsof -i :5432

# If ports are in use, change them in docker-compose.yml
```

### Database connection error

```bash
# Check if postgres is healthy
docker-compose ps

# View postgres logs
docker-compose logs postgres

# Rebuild postgres container
docker-compose down
rm -rf postgres_data
docker-compose up -d postgres
docker-compose up -d
```

### Frontend can't reach API

1. Check backend is running: `docker-compose logs backend`
2. Verify API URL in `frontend/.env.local`:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```
3. If using Docker Desktop on Windows, use `host.docker.internal` instead of `localhost`

### Memory issues

```bash
# Docker Desktop settings:
# - Preferences → Resources → Memory: Increase to 4-8GB
# - Preferences → Resources → CPUs: Set to 4+
```

## What's Next?

1. **Read the docs**: Check `README.md` and `ARCHITECTURE.md`
2. **Explore the API**: Visit http://localhost:8000/docs
3. **Customize**: Edit components in `frontend/components/`
4. **Deploy**: Follow production setup in `README.md`

## Getting Help

### Common Issues

| Issue | Solution |
|-------|----------|
| Port already in use | Change port in docker-compose.yml |
| Database won't start | Remove postgres_data folder and restart |
| Frontend shows blank | Check browser console for errors |
| API returns 401 | Get new token - login at /auth/login |
| Rate limit error | Wait 1 minute or use different IP |

### Debug Mode

Enable detailed logging:

Edit `backend/.env`:
```
DEBUG=True
LOG_LEVEL=DEBUG
```

Then restart: `docker-compose restart backend`

## Performance Tips

1. **Cache**: Redis stores analyses for 1 hour
2. **Pagination**: Use `skip` and `limit` parameters
3. **Filtering**: Use `domain` parameter to filter history
4. **Batch**: Don't analyze the same URL twice within 1 hour

## Security Checklist

- [ ] Change SECRET_KEY in `.env`
- [ ] Change DB_PASSWORD in `.env`
- [ ] Update CORS_ORIGINS in `backend/.env`
- [ ] Enable SSL/TLS for production
- [ ] Disable DEBUG in production
- [ ] Set strong passwords for admin users
- [ ] Regularly update Docker images

## Next Steps

Ready to go to production? See the `README.md` for:
- SSL/TLS setup
- Systemd service configuration
- Performance optimization
- Monitoring setup
