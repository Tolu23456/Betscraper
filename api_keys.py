
import secrets
import hashlib
from datetime import datetime
from typing import Dict, Optional, Tuple, List
from models import APIKeyInfo
from supabase_client import get_supabase_client
import logging

logger = logging.getLogger(__name__)


class APIKeyManager:
    def __init__(self):
        self.supabase = get_supabase_client()
    
    def _hash_secret(self, secret: str) -> str:
        return hashlib.sha256(secret.encode()).hexdigest()
    
    def create_api_key(self, name: str, description: Optional[str] = None) -> Tuple[str, str]:
        api_key = f"fms_{secrets.token_urlsafe(32)}"
        secret_key = secrets.token_urlsafe(48)
        secret_hash = self._hash_secret(secret_key)
        
        try:
            self.supabase.table('api_keys').insert({
                'api_key': api_key,
                'secret_hash': secret_hash,
                'name': name,
                'description': description,
                'created_at': datetime.now().isoformat()
            }).execute()
            
            logger.info(f"Created API key for: {name}")
            return api_key, secret_key
        except Exception as e:
            logger.error(f"Error creating API key: {e}")
            raise
    
    def validate_api_key(self, api_key: str, secret_key: str) -> bool:
        try:
            result = self.supabase.table('api_keys').select('secret_hash').eq('api_key', api_key).execute()
            
            if not result.data or len(result.data) == 0:
                logger.warning(f"API key not found: {api_key[:10]}...")
                return False
            
            stored_hash = result.data[0]['secret_hash']
            provided_hash = self._hash_secret(secret_key)
            
            is_valid = stored_hash == provided_hash
            if not is_valid:
                logger.warning(f"Invalid secret key for API key: {api_key[:10]}...")
            
            return is_valid
        except Exception as e:
            logger.error(f"Error validating API key: {e}")
            return False
    
    def list_api_keys(self) -> List[APIKeyInfo]:
        try:
            result = self.supabase.table('api_keys').select('api_key, name, description, created_at').execute()
            
            return [
                APIKeyInfo(
                    api_key=row['api_key'],
                    name=row['name'],
                    description=row.get('description'),
                    created_at=datetime.fromisoformat(row['created_at'])
                )
                for row in result.data
            ]
        except Exception as e:
            logger.error(f"Error listing API keys: {e}")
            return []
