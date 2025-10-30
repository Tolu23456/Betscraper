import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Optional
from models import FootballMatch
from config import ScraperConfig
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FootballScraper:
    def __init__(self):
        self.matches: List[FootballMatch] = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_demo_matches(self) -> List[FootballMatch]:
        logger.info("Generating demo football match data...")
        
        leagues = ["Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1"]
        teams = {
            "Premier League": ["Manchester City", "Arsenal", "Liverpool", "Chelsea", "Manchester United", "Tottenham"],
            "La Liga": ["Real Madrid", "Barcelona", "Atletico Madrid", "Sevilla", "Real Sociedad", "Valencia"],
            "Serie A": ["Inter Milan", "AC Milan", "Juventus", "Napoli", "Roma", "Lazio"],
            "Bundesliga": ["Bayern Munich", "Borussia Dortmund", "RB Leipzig", "Bayer Leverkusen", "Union Berlin", "Freiburg"],
            "Ligue 1": ["PSG", "Marseille", "Monaco", "Lyon", "Lille", "Nice"]
        }
        
        matches = []
        base_date = datetime.now()
        
        for i in range(20):
            league = random.choice(leagues)
            league_teams = teams[league]
            home_team = random.choice(league_teams)
            away_team = random.choice([t for t in league_teams if t != home_team])
            
            match_date = base_date + timedelta(days=random.randint(0, 14))
            
            home_odds = round(random.uniform(1.5, 5.0), 2)
            draw_odds = round(random.uniform(2.8, 4.5), 2)
            away_odds = round(random.uniform(1.5, 5.0), 2)
            
            match = FootballMatch(
                id=f"match_{i+1}",
                home_team=home_team,
                away_team=away_team,
                league=league,
                match_date=match_date,
                home_odds=home_odds,
                draw_odds=draw_odds,
                away_odds=away_odds,
                source="Demo Data",
                scraped_at=datetime.now()
            )
            matches.append(match)
        
        logger.info(f"Generated {len(matches)} demo matches")
        return matches
    
    def scrape_real_sites(self) -> List[FootballMatch]:
        """Scrape actual betting sites - implement your scraping logic here"""
        all_matches = []
        enabled_sites = ScraperConfig.get_enabled_sites()
        
        if not enabled_sites:
            logger.warning("No betting sites enabled, using demo data")
            return self.scrape_demo_matches()
        
        for site in enabled_sites:
            try:
                logger.info(f"Scraping {site.name} at {site.url}...")
                # TODO: Implement actual scraping logic for each site
                # Example:
                # response = requests.get(site.url, headers=self.headers)
                # soup = BeautifulSoup(response.content, 'html.parser')
                # matches = self.parse_matches(soup, site.name)
                # all_matches.extend(matches)
                
                logger.warning(f"Scraping not yet implemented for {site.name}")
            except Exception as e:
                logger.error(f"Error scraping {site.name}: {e}")
        
        return all_matches if all_matches else self.scrape_demo_matches()
    
    def scrape_matches(self) -> List[FootballMatch]:
        try:
            # Use demo data for now, switch to scrape_real_sites() when ready
            matches = self.scrape_demo_matches()
            self.matches = matches
            return matches
        except Exception as e:
            logger.error(f"Error scraping matches: {e}")
            return []
    
    def get_matches(self) -> List[FootballMatch]:
        return self.matches
    
    def filter_matches(
        self,
        league: Optional[str] = None,
        team: Optional[str] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None
    ) -> List[FootballMatch]:
        filtered = self.matches
        
        if league:
            filtered = [m for m in filtered if m.league.lower() == league.lower()]
        
        if team:
            team_lower = team.lower()
            filtered = [
                m for m in filtered 
                if team_lower in m.home_team.lower() or team_lower in m.away_team.lower()
            ]
        
        if date_from:
            filtered = [m for m in filtered if m.match_date >= date_from]
        
        if date_to:
            filtered = [m for m in filtered if m.match_date <= date_to]
        
        return filtered
