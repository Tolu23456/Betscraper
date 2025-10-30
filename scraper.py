
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from models import FootballMatch
from supabase_client import get_supabase_client
import logging
import random
import json
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIScraperEngine:
    """AI-powered scraper that adapts to website structure changes"""
    
    def __init__(self):
        self.supabase = get_supabase_client()
        self.learned_patterns = self._load_learned_patterns()
    
    def _load_learned_patterns(self) -> Dict:
        """Load previously learned scraping patterns from Supabase"""
        try:
            result = self.supabase.table('scraper_patterns').select('*').execute()
            patterns = {}
            for row in result.data:
                patterns[row['site_id']] = json.loads(row['patterns'])
            return patterns
        except Exception as e:
            logger.error(f"Error loading patterns: {e}")
            return {}
    
    def _save_learned_patterns(self):
        """Save learned patterns to Supabase"""
        try:
            for site_id, patterns in self.learned_patterns.items():
                self.supabase.table('scraper_patterns').upsert({
                    'site_id': site_id,
                    'patterns': json.dumps(patterns),
                    'updated_at': datetime.now().isoformat()
                }).execute()
        except Exception as e:
            logger.error(f"Error saving patterns: {e}")
    
    def detect_match_structure(self, html_content: str, site_id: str) -> Dict:
        """AI-based detection of match data structure in HTML"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        if site_id in self.learned_patterns:
            logger.info(f"Using learned patterns for {site_id}")
            return self.learned_patterns[site_id]
        
        potential_selectors = {
            'match_containers': [],
            'team_names': [],
            'odds': [],
            'dates': []
        }
        
        for pattern in ['match', 'event', 'game', 'fixture']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['match_containers'].append(f".{elements[0].get('class')[0]}")
        
        for pattern in ['team', 'club', 'participant']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['team_names'].append(f".{elements[0].get('class')[0]}")
        
        for pattern in ['odd', 'price', 'decimal', 'coefficient']:
            elements = soup.find_all(class_=re.compile(pattern, re.I))
            if elements:
                potential_selectors['odds'].append(f".{elements[0].get('class')[0]}")
        
        self.learned_patterns[site_id] = potential_selectors
        self._save_learned_patterns()
        
        return potential_selectors
    
    def extract_matches(self, html_content: str, site_id: str, site_name: str) -> List[FootballMatch]:
        """Extract match data using AI-detected patterns with enhanced detection"""
        soup = BeautifulSoup(html_content, 'html.parser')
        matches = []
        
        structure = self.detect_match_structure(html_content, site_id)
        
        try:
            # Try multiple strategies to find matches
            match_elements = []
            
            # Strategy 1: Look for common class patterns
            for pattern in [r'match', r'event', r'game', r'fixture', r'odds', r'market']:
                elements = soup.find_all(['div', 'tr', 'li', 'article', 'section'], 
                                        class_=re.compile(pattern, re.I))
                if elements:
                    match_elements.extend(elements)
            
            # Strategy 2: Look for table rows with team data
            table_rows = soup.find_all('tr')
            match_elements.extend(table_rows)
            
            # Remove duplicates
            seen = set()
            unique_elements = []
            for elem in match_elements:
                elem_id = id(elem)
                if elem_id not in seen:
                    seen.add(elem_id)
                    unique_elements.append(elem)
            
            logger.info(f"Found {len(unique_elements)} potential match elements to analyze")
            
            for i, element in enumerate(unique_elements[:50]):  # Increased from 10 to 50
                try:
                    text = element.get_text(separator=' ', strip=True)
                    
                    # Enhanced team name detection
                    # Pattern 1: Team vs Team
                    team_match = re.search(r'([A-Z][a-zA-Z\s&\'\-\.]+?)\s+(?:vs\.?|v\.?|versus|\-|@)\s+([A-Z][a-zA-Z\s&\'\-\.]+)', text, re.I)
                    
                    if not team_match:
                        # Pattern 2: Team @ Team or Team - Team
                        team_match = re.search(r'([A-Z][a-zA-Z\s&\'\-\.]{2,})\s+[@\-]\s+([A-Z][a-zA-Z\s&\'\-\.]{2,})', text)
                    
                    if team_match:
                        home_team = team_match.group(1).strip()
                        away_team = team_match.group(2).strip()
                        
                        # Skip if teams are too short or identical
                        if len(home_team) < 3 or len(away_team) < 3 or home_team == away_team:
                            continue
                        
                        # Extract odds - look for decimal odds pattern
                        odds = re.findall(r'\b([1-9]\d*\.\d{2})\b', text)
                        
                        # Try to detect league
                        league = "Unknown"
                        league_patterns = {
                            r'premier\s*league': 'Premier League',
                            r'la\s*liga': 'La Liga',
                            r'serie\s*a': 'Serie A',
                            r'bundesliga': 'Bundesliga',
                            r'ligue\s*1': 'Ligue 1',
                            r'champions\s*league': 'Champions League',
                            r'europa\s*league': 'Europa League'
                        }
                        for pattern, league_name in league_patterns.items():
                            if re.search(pattern, text, re.I):
                                league = league_name
                                break
                        
                        # Try to detect date/time
                        match_date = datetime.now() + timedelta(days=random.randint(0, 7))
                        date_match = re.search(r'(\d{1,2})[/\-](\d{1,2})', text)
                        if date_match:
                            try:
                                day = int(date_match.group(1))
                                month = int(date_match.group(2))
                                if 1 <= day <= 31 and 1 <= month <= 12:
                                    match_date = datetime.now().replace(day=day, month=month)
                            except:
                                pass
                        
                        match = FootballMatch(
                            id=f"{site_id}_{i}_{int(datetime.now().timestamp())}",
                            home_team=home_team,
                            away_team=away_team,
                            league=league,
                            match_date=match_date,
                            home_odds=float(odds[0]) if len(odds) > 0 else None,
                            draw_odds=float(odds[1]) if len(odds) > 1 else None,
                            away_odds=float(odds[2]) if len(odds) > 2 else None,
                            source=site_name,
                            scraped_at=datetime.now()
                        )
                        matches.append(match)
                        logger.debug(f"Extracted: {home_team} vs {away_team}")
                        
                except Exception as e:
                    logger.debug(f"Error extracting match from element: {e}")
                    continue
            
            logger.info(f"Successfully extracted {len(matches)} matches")
            
        except Exception as e:
            logger.error(f"Error in AI extraction: {e}")
        
        return matches


class FootballScraper:
    def __init__(self):
        self.supabase = get_supabase_client()
        self.matches: List[FootballMatch] = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
        self.ai_engine = AIScraperEngine()
        self._load_matches_from_db()
    
    def _load_matches_from_db(self):
        """Load matches from Supabase"""
        try:
            result = self.supabase.table('matches').select('*').execute()
            self.matches = [FootballMatch(**match) for match in result.data]
            logger.info(f"Loaded {len(self.matches)} matches from Supabase")
        except Exception as e:
            logger.error(f"Error loading matches from Supabase: {e}")
            self.matches = []
    
    def _save_matches_to_db(self):
        """Save matches to Supabase"""
        try:
            # Delete old matches
            self.supabase.table('matches').delete().neq('id', '').execute()
            
            # Insert new matches
            matches_data = [m.model_dump(mode='json') for m in self.matches]
            if matches_data:
                self.supabase.table('matches').insert(matches_data).execute()
            logger.info(f"Saved {len(self.matches)} matches to Supabase")
        except Exception as e:
            logger.error(f"Error saving matches to Supabase: {e}")
    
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
            
            match = FootballMatch(
                id=f"match_{i+1}",
                home_team=home_team,
                away_team=away_team,
                league=league,
                match_date=match_date,
                home_odds=round(random.uniform(1.5, 5.0), 2),
                draw_odds=round(random.uniform(2.8, 4.5), 2),
                away_odds=round(random.uniform(1.5, 5.0), 2),
                source="Demo Data",
                scraped_at=datetime.now()
            )
            matches.append(match)
        
        logger.info(f"Generated {len(matches)} demo matches")
        return matches
    
    def scrape_real_site(self, site: Dict) -> List[FootballMatch]:
        """Scrape a single betting site using AI detection with retry logic"""
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Scraping {site['name']} at {site['url']} (attempt {attempt + 1}/{max_retries})...")
                
                # Add session for better connection handling
                session = requests.Session()
                session.headers.update(self.headers)
                
                response = session.get(
                    site['url'], 
                    timeout=15,
                    allow_redirects=True,
                    verify=True
                )
                
                # Check if we got HTML content
                content_type = response.headers.get('content-type', '')
                if 'text/html' not in content_type.lower():
                    logger.warning(f"{site['name']}: Response is not HTML (got {content_type})")
                    if attempt < max_retries - 1:
                        import time
                        time.sleep(retry_delay)
                        continue
                    return []
                
                # Check status code
                if response.status_code == 403:
                    logger.warning(f"{site['name']}: Access forbidden (403). Site may have anti-bot protection.")
                    logger.info(f"Tip: Try using sites without strong anti-scraping measures, or add a simpler betting odds comparison site.")
                    return []
                elif response.status_code == 503:
                    logger.warning(f"{site['name']}: Service unavailable (503). Retrying...")
                    if attempt < max_retries - 1:
                        import time
                        time.sleep(retry_delay * 2)
                        continue
                    return []
                
                response.raise_for_status()
                
                # Try to extract matches
                matches = self.ai_engine.extract_matches(response.text, site['id'], site['name'])
                
                if matches:
                    logger.info(f"✓ Successfully extracted {len(matches)} matches from {site['name']}")
                    return matches
                else:
                    logger.warning(f"{site['name']}: No matches found in HTML. The site structure may not be compatible.")
                    if attempt < max_retries - 1:
                        logger.info(f"Retrying with different approach...")
                        import time
                        time.sleep(retry_delay)
                        continue
                    return []
                
            except requests.exceptions.Timeout:
                logger.error(f"{site['name']}: Request timeout")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    continue
            except requests.exceptions.ConnectionError as e:
                logger.error(f"{site['name']}: Connection error - {str(e)[:100]}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    continue
            except requests.exceptions.RequestException as e:
                logger.error(f"{site['name']}: Request failed - {str(e)[:100]}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    continue
            except Exception as e:
                logger.error(f"{site['name']}: Unexpected error - {str(e)[:100]}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    continue
        
        logger.warning(f"{site['name']}: All {max_retries} scraping attempts failed")
        return []
    
    def scrape_matches(self) -> List[FootballMatch]:
        """Scrape all enabled betting sites"""
        try:
            result = self.supabase.table('betting_sites').select('*').eq('enabled', True).execute()
            enabled_sites = result.data
            
            if not enabled_sites:
                logger.warning("No betting sites enabled, using demo data")
                matches = self.scrape_demo_matches()
            else:
                all_matches = []
                for site in enabled_sites:
                    site_matches = self.scrape_real_site(site)
                    all_matches.extend(site_matches)
                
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
