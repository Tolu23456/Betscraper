# Football Match Scraper API

## Overview
A FastAPI-based application that scrapes football match data from betting sites and exposes it through authenticated REST API endpoints. Other websites can register for API access and consume the match data using API keys and secret keys.

## Current State
- **Version**: 1.0.0
- **Status**: Active Development
- **Last Updated**: October 30, 2025

## Recent Changes
- Initial project setup with FastAPI framework
- Implemented API key registration system with secure secret key generation and validation
- Created web scraper module for collecting football match data (currently using demo data)
- Built RESTful endpoints for match data retrieval with filtering capabilities
- Set up automated scraping scheduler (runs every 2 hours)
- Added authentication middleware using API key + secret key headers

## Features

### API Key Management
- Register new API keys with custom names and descriptions
- Secure secret key generation using cryptographic random functions
- Secret keys are hashed and stored securely (SHA-256)
- Authentication required for all match data endpoints

### Football Match Data
- Scrapes match data including teams, leagues, dates, and betting odds
- Supports filtering by league, team, and date range
- Demo data includes matches from Premier League, La Liga, Serie A, Bundesliga, and Ligue 1
- Automatic refresh every 2 hours via background scheduler

### REST API Endpoints
- `POST /api/register` - Register a new API key
- `GET /api/matches` - Get filtered matches (requires auth)
- `GET /api/matches/all` - Get all matches (requires auth)
- `GET /api/leagues` - List all available leagues (requires auth)
- `GET /api/teams` - List all teams, optionally filtered by league (requires auth)
- `POST /api/scrape` - Manually trigger scraping (requires auth)
- `GET /health` - Health check endpoint
- `GET /` - API information
- `GET /docs` - Interactive API documentation (Swagger UI)

## Architecture

### Project Structure
```
.
├── main.py          # FastAPI application with endpoints and scheduler
├── models.py        # Pydantic data models
├── api_keys.py      # API key management and validation
├── scraper.py       # Web scraping functionality
├── pyproject.toml   # Python dependencies (managed by uv)
└── replit.md        # This file
```

### Technology Stack
- **Framework**: FastAPI
- **Server**: Uvicorn (ASGI)
- **Scraping**: BeautifulSoup4, Requests, Trafilatura
- **Scheduling**: APScheduler
- **Validation**: Pydantic
- **Security**: Python secrets module, hashlib

### Data Flow
1. Background scheduler scrapes betting sites every 2 hours
2. Match data is stored in-memory
3. External apps register for API access via `/api/register`
4. Apps authenticate using X-API-Key and X-Secret-Key headers
5. Apps query match data through various endpoints

## Quick Start Guide

### 1. Register for API Access
```bash
curl -X POST http://your-app-url/api/register \
  -H "Content-Type: application/json" \
  -d '{"name": "My App", "description": "My football app"}'
```

Response:
```json
{
  "api_key": "your_api_key_here",
  "secret_key": "your_secret_key_here",
  "name": "My App",
  "created_at": "2025-10-30T12:00:00",
  "message": "Store the secret key securely. It will not be shown again."
}
```

### 2. Use Your Credentials
All match data endpoints require two headers:
- `X-API-Key`: Your API key from registration
- `X-Secret-Key`: Your secret key from registration

### 3. Get Match Data
```bash
# Get all matches
curl -H "X-API-Key: your_api_key" \
     -H "X-Secret-Key: your_secret_key" \
     http://your-app-url/api/matches/all

# Filter by league
curl -H "X-API-Key: your_api_key" \
     -H "X-Secret-Key: your_secret_key" \
     "http://your-app-url/api/matches?league=Premier%20League"

# Filter by team
curl -H "X-API-Key: your_api_key" \
     -H "X-Secret-Key: your_secret_key" \
     "http://your-app-url/api/matches?team=Arsenal"

# Get available leagues
curl -H "X-API-Key: your_api_key" \
     -H "X-Secret-Key: your_secret_key" \
     http://your-app-url/api/leagues
```

## Next Steps
- Add PostgreSQL database for persistent storage
- Implement actual betting site scrapers (currently using demo data)
- Add rate limiting per API key
- Create admin dashboard for API key management
- Add webhook notifications for new match data
- Support multiple betting sites
