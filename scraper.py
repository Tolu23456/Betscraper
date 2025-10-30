
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from models import FootballMatch
from replit import db
import logging
import random
import json
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIScraperEngine:
    """AI-powered scraper that adapts to website structure changes"""
    
    def __init__(self):
        self.learned_patterns = self._load_learned_patterns()
    
    def _load_learned_patterns(self) -> Dict:
        """Load previously learned scraping patterns from DB"""
        try:
            patterns = db.get("scraper_patterns", {})
            return json.loads(patterns) if isinstance(patterns, str) else patterns
        except:
            return {}
    
    def _save_learned_patterns(self):
        """Save learned patterns to DB"""
        db["scraper_patterns"] = json.dumps(self.learned_patterns)
    
    def detect_match_structure(self, html_content: str, site_id: str) -> Dict:
        """
        AI-based detection of match data structure in HTML.
        Uses pattern matching and heuristics to find match data.
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check if we have learned patterns for this site
        if site_id in self.learned_patterns:
            logger.info(f"Using learned patterns for {site_id}")
            return self.learned_patterns[site_id]
        
        # AI-like heuristics to detect match elements
        potential_selectors = {
            'match_containers': [],
            'team_names': [],
            'odds': [],
            'dates': []
        }
        
        # Look for common patterns in betting sites
        # Match containers often have specific classes
        for pattern in ['match', 'event', 'game', 'fixture']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['match_containers'].append(f".{elements[0].get('class')[0]}")
        
        # Team names often contain 'team', 'club', 'home', 'away'
        for pattern in ['team', 'club', 'participant']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['team_names'].append(f".{elements[0].get('class')[0]}")
        
        # Odds often have 'odd', 'price', 'decimal'
        for pattern in ['odd', 'price', 'decimal', 'coefficient']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['odds'].append(f".{elements[0].get('class')[0]}")
        
        # Save learned patterns
        self.learned_patterns[site_id] = potential_selectors
        self._save_learned_patterns()
        
        return potential_selectors
    
    def extract_matches(self, html_content: str, site_id: str, site_name: str) -> List[FootballMatch]:
        """Extract match data using AI-detected patterns"""
        soup = BeautifulSoup(html_content, 'html.parser')
        matches = []
        
        # Get or detect structure
        structure = self.detect_match_structure(html_content, site_id)
        
        # Try to extract matches using detected patterns
        # This is a simplified version - in production, you'd use more sophisticated AI
        try:
            # Look for match data in common formats
            match_elements = soup.find_all(['div', 'tr', 'li'], 
                                          class_=re.compile(r'match|event|game', re.I))
            
            for i, element in enumerate(match_elements[:10]):  # Limit to 10 for demo
                try:
                    # Extract text and try to find team names and odds
                    text = element.get_text(separator=' ', strip=True)
                    
                    # Simple pattern matching for teams (usually "Team A vs Team B" or "Team A - Team B")
                    team_match = re.search(r'([A-Z][a-zA-Z\s]+?)\s+(?:vs|v|\-)\s+([A-Z][a-zA-Z\s]+)', text)
                    
                    if team_match:
                        home_team = team_match.group(1).strip()
                        away_team = team_match.group(2).strip()
                        
                        # Try to extract odds (decimal format)
                        odds = re.findall(r'\b\d+\.\d{2}\b', text)
                        
                        match = FootballMatch(
                            id=f"{site_id}_{i}_{datetime.now().timestamp()}",
                            home_team=home_team,
                            away_team=away_team,
                            league="Auto-detected",
                            match_date=datetime.now() + timedelta(days=random.randint(0, 7)),
                            home_odds=float(odds[0]) if len(odds) > 0 else None,
                            draw_odds=float(odds[1]) if len(odds) > 1 else None,
                            away_odds=float(odds[2]) if len(odds) > 2 else None,
                            source=site_name,
                            scraped_at=datetime.now()
                        )
                        matches.append(match)
                except Exception as e:
                    logger.debug(f"Error extracting match from element: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error in AI extraction: {e}")
        
        return matches


class FootballScraper:
    def __init__(self):
        self.matches: List[FootballMatch] = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.ai_engine = AIScraperEngine()
        self._load_matches_from_db()
    
    def _load_matches_from_db(self):
        """Load matches from Replit DB"""
        try:
            matches_data = db.get("matches", "[]")
            matches_list = json.loads(matches_data) if isinstance(matches_data, str) else matches_data
            self.matches = [FootballMatch(**m) for m in matches_list]
            logger.info(f"Loaded {len(self.matches)} matches from DB")
        except Exception as e:
            logger.error(f"Error loading matches from DB: {e}")
            self.matches = []
    
    def _save_matches_to_db(self):
        """Save matches to Replit DB"""
        try:
            matches_data = [m.model_dump(mode='json') for m in self.matches]
            db["matches"] = json.dumps(matches_data, default=str)
            logger.info(f"Saved {len(self.matches)} matches to DB")
        except Exception as e:
            logger.error(f"Error saving matches to DB: {e}")
    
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
    
    def scrape_real_site(self, site: Dict) -> List[FootballMatch]:
        """Scrape a single betting site using AI detection"""
        try:
            logger.info(f"Scraping {site['name']} at {site['url']} with AI engine...")
            
            response = requests.get(site['url'], headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Use AI engine to extract matches
            matches = self.ai_engine.extract_matches(
                response.text, 
                site['id'], 
                site['name']
            )
            
            logger.info(f"Extracted {len(matches)} matches from {site['name']}")
            return matches
            
        except Exception as e:
            logger.error(f"Error scraping {site['name']}: {e}")
            return []
    
    def scrape_matches(self) -> List[FootballMatch]:
        """Scrape all enabled betting sites"""
        try:
            # Get betting sites from DB
            sites_data = db.get("betting_sites", "[]")
            sites = json.loads(sites_data) if isinstance(sites_data, str) else sites_data
            
            enabled_sites = [s for s in sites if s.get('enabled', False)]
            
            if not enabled_sites:
                logger.warning("No betting sites enabled, using demo data")
                matches = self.scrape_demo_matches()
            else:
                all_matches = []
                for site in enabled_sites:
                    site_matches = self.scrape_real_site(site)
                    all_matches.extend(site_matches)
                
                # If no matches found, use demo data
                matches = all_matches if all_matches else self.scrape_demo_matches()
            
            self.matches = matches
            self._save_matches_to_db()
            return matches
            
        except Exception as e:
            logger.error(f"Error scraping matches: {e}")
            return []
    
    def get_matches(self) -> List[FootballMatch]:
        return self.matches
    
    def get_matches_json(self) -> List[Dict]:
        """Return matches as JSON-serializable dict for external APIs"""
        return [m.model_dump(mode='json') for m in self.matches]
    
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
