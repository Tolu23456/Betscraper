
import os
import json
from pathlib import Path
from supabase import create_client, Client
import logging

logger = logging.getLogger(__name__)

# Load credentials from JSON file or environment variables
def load_credentials():
    credentials_file = Path(__file__).parent / "credentials.json"
    
    if credentials_file.exists():
        try:
            with open(credentials_file, 'r') as f:
                creds = json.load(f)
                return creds.get("SUPABASE_URL", ""), creds.get("SUPABASE_KEY", "")
        except Exception as e:
            logger.error(f"Error loading credentials from file: {e}")
    
    # Fallback to environment variables
    return os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_KEY", "")

SUPABASE_URL, SUPABASE_KEY = load_credentials()

if not SUPABASE_URL or not SUPABASE_KEY:
    logger.warning("Supabase credentials not found in file or environment variables")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None


def get_supabase_client() -> Client:
    """Get Supabase client instance"""
    if not supabase:
        raise Exception("Supabase client not initialized. Set SUPABASE_URL and SUPABASE_KEY environment variables.")
    return supabase
