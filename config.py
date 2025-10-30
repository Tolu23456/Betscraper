
from typing import List
from pydantic import BaseModel, HttpUrl


class BettingSite(BaseModel):
    name: str
    url: str
    enabled: bool = True


class ScraperConfig:
    """Configuration for betting sites to scrape"""
    
    BETTING_SITES: List[BettingSite] = [
        BettingSite(
            name="Bet365",
            url="https://www.bet365.com",
            enabled=False  # Set to True when implementing actual scraper
        ),
        BettingSite(
            name="Betway",
            url="https://www.betway.com",
            enabled=False
        ),
        BettingSite(
            name="888Sport",
            url="https://www.888sport.com",
            enabled=False
        ),
        BettingSite(
            name="William Hill",
            url="https://www.williamhill.com",
            enabled=False
        ),
    ]
    
    @classmethod
    def get_enabled_sites(cls) -> List[BettingSite]:
        return [site for site in cls.BETTING_SITES if site.enabled]
    
    @classmethod
    def add_site(cls, name: str, url: str, enabled: bool = True):
        cls.BETTING_SITES.append(BettingSite(name=name, url=url, enabled=enabled))
    
    @classmethod
    def get_site_by_name(cls, name: str) -> BettingSite:
        for site in cls.BETTING_SITES:
            if site.name.lower() == name.lower():
                return site
        return None
