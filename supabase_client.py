
import os
from supabase import create_client, Client
import logging

logger = logging.getLogger(__name__)

# Initialize Supabase client
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")

if not SUPABASE_URL or not SUPABASE_KEY:
    logger.warning("Supabase credentials not found in environment variables")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None


def get_supabase_client() -> Client:
    """Get Supabase client instance"""
    if not supabase:
        raise Exception("Supabase client not initialized. Set SUPABASE_URL and SUPABASE_KEY environment variables.")
    return supabase
