from fastapi import FastAPI, HTTPException, Depends, Security, Header
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from apscheduler.schedulers.background import BackgroundScheduler
from typing import List, Optional, Dict
from datetime import datetime
from replit import db
import logging
import json

from models import (
    FootballMatch, 
    APIKeyCreate, 
    APIKeyResponse, 
    APIKeyInfo, 
    MatchQuery
)
from api_keys import APIKeyManager
from scraper import FootballScraper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Football Match Scraper API",
    description="API for scraping and serving football match data from betting sites",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

api_key_manager = APIKeyManager()
scraper = FootballScraper()
scheduler = BackgroundScheduler()

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
secret_key_header = APIKeyHeader(name="X-Secret-Key", auto_error=False)


async def validate_credentials(
    api_key: Optional[str] = Header(None, alias="X-API-Key"),
    secret_key: Optional[str] = Header(None, alias="X-Secret-Key")
):
    if not api_key or not secret_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API key or secret key. Include X-API-Key and X-Secret-Key headers."
        )
    
    if not api_key_manager.validate_api_key(api_key, secret_key):
        raise HTTPException(
            status_code=403,
            detail="Invalid API key or secret key"
        )
    
    return api_key


def scrape_job():
    logger.info("Running scheduled scraping job...")
    try:
        matches = scraper.scrape_matches()
        logger.info(f"Successfully scraped {len(matches)} matches")
    except Exception as e:
        logger.error(f"Error in scheduled scraping: {e}")


@app.on_event("startup")
async def startup_event():
    logger.info("Starting Football Match Scraper API...")
    
    matches = scraper.scrape_matches()
    logger.info(f"Initial scrape completed: {len(matches)} matches")
    
    scheduler.add_job(scrape_job, 'interval', hours=2)
    scheduler.start()
    logger.info("Scheduler started - scraping every 2 hours")


@app.on_event("shutdown")
async def shutdown_event():
    scheduler.shutdown()
    logger.info("Scheduler stopped")


from fastapi.responses import FileResponse

@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "matches_count": len(scraper.get_matches()),
        "api_keys_count": len(api_key_manager.list_api_keys())
    }


@app.post("/api/register", response_model=APIKeyResponse)
async def register_api_key(key_data: APIKeyCreate):
    api_key, secret_key = api_key_manager.create_api_key(
        name=key_data.name,
        description=key_data.description
    )
    
    return APIKeyResponse(
        api_key=api_key,
        secret_key=secret_key,
        name=key_data.name,
        created_at=datetime.now()
    )


@app.get("/api/keys", response_model=List[APIKeyInfo])
async def list_api_keys(credentials: str = Depends(validate_credentials)):
    return api_key_manager.list_api_keys()


@app.get("/api/matches", response_model=List[FootballMatch])
async def get_matches(
    league: Optional[str] = None,
    team: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    credentials: str = Depends(validate_credentials)
):
    matches = scraper.filter_matches(
        league=league,
        team=team,
        date_from=date_from,
        date_to=date_to
    )
    
    return matches


@app.get("/api/matches/all", response_model=List[FootballMatch])
async def get_all_matches(credentials: str = Depends(validate_credentials)):
    return scraper.get_matches()


@app.get("/api/matches/json")
async def get_matches_json(
    league: Optional[str] = None,
    team: Optional[str] = None,
    credentials: str = Depends(validate_credentials)
):
    """Return matches as pure JSON for external websites"""
    matches = scraper.filter_matches(league=league, team=team)
    return JSONResponse(content={
        "status": "success",
        "count": len(matches),
        "matches": [m.model_dump(mode='json') for m in matches]
    })


@app.get("/api/leagues")
async def get_leagues(credentials: str = Depends(validate_credentials)):
    matches = scraper.get_matches()
    leagues = list(set(m.league for m in matches))
    return {"leagues": sorted(leagues)}


@app.get("/api/teams")
async def get_teams(
    league: Optional[str] = None,
    credentials: str = Depends(validate_credentials)
):
    matches = scraper.get_matches()
    
    if league:
        matches = [m for m in matches if m.league.lower() == league.lower()]
    
    teams = set()
    for match in matches:
        teams.add(match.home_team)
        teams.add(match.away_team)
    
    return {"teams": sorted(list(teams))}


@app.post("/api/scrape")
async def trigger_scrape(credentials: str = Depends(validate_credentials)):
    try:
        matches = scraper.scrape_matches()
        return {
            "status": "success",
            "matches_count": len(matches),
            "message": "Scraping completed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")


@app.get("/api/scraper/sites")
async def get_scraper_sites(credentials: str = Depends(validate_credentials)):
    """Get list of configured betting sites from DB"""
    try:
        sites_data = db.get("betting_sites", "[]")
        sites = json.loads(sites_data) if isinstance(sites_data, str) else sites_data
        return {"sites": sites}
    except Exception as e:
        return {"sites": []}


@app.post("/api/scraper/sites")
async def add_betting_site(
    site_data: Dict,
    credentials: str = Depends(validate_credentials)
):
    """Add a new betting site to scrape"""
    try:
        sites_data = db.get("betting_sites", "[]")
        sites = json.loads(sites_data) if isinstance(sites_data, str) else sites_data
        
        # Generate ID
        site_id = f"site_{len(sites) + 1}"
        
        new_site = {
            "id": site_id,
            "name": site_data.get("name"),
            "url": site_data.get("url"),
            "enabled": site_data.get("enabled", True)
        }
        
        sites.append(new_site)
        db["betting_sites"] = json.dumps(sites)
        
        return {
            "status": "success",
            "message": "Betting site added successfully",
            "site": new_site
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add site: {str(e)}")


@app.put("/api/scraper/sites/{site_id}")
async def update_betting_site(
    site_id: str,
    site_data: Dict,
    credentials: str = Depends(validate_credentials)
):
    """Update a betting site"""
    try:
        sites_data = db.get("betting_sites", "[]")
        sites = json.loads(sites_data) if isinstance(sites_data, str) else sites_data
        
        for site in sites:
            if site["id"] == site_id:
                site["name"] = site_data.get("name", site["name"])
                site["url"] = site_data.get("url", site["url"])
                site["enabled"] = site_data.get("enabled", site["enabled"])
                break
        
        db["betting_sites"] = json.dumps(sites)
        
        return {"status": "success", "message": "Site updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/scraper/sites/{site_id}")
async def delete_betting_site(
    site_id: str,
    credentials: str = Depends(validate_credentials)
):
    """Delete a betting site"""
    try:
        sites_data = db.get("betting_sites", "[]")
        sites = json.loads(sites_data) if isinstance(sites_data, str) else sites_data
        
        sites = [s for s in sites if s["id"] != site_id]
        db["betting_sites"] = json.dumps(sites)
        
        return {"status": "success", "message": "Site deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
