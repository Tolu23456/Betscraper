import secrets
import hashlib
from datetime import datetime
from typing import Dict, Optional, Tuple
from models import APIKeyInfo


class APIKeyManager:
    def __init__(self):
        self.api_keys: Dict[str, dict] = {}
    
    def generate_api_key(self) -> str:
        return secrets.token_urlsafe(32)
    
    def generate_secret_key(self) -> str:
        return secrets.token_urlsafe(48)
    
    def hash_secret(self, secret_key: str) -> str:
        return hashlib.sha256(secret_key.encode()).hexdigest()
    
    def create_api_key(self, name: str, description: Optional[str] = None) -> Tuple[str, str]:
        api_key = self.generate_api_key()
        secret_key = self.generate_secret_key()
        hashed_secret = self.hash_secret(secret_key)
        
        self.api_keys[api_key] = {
            "name": name,
            "description": description,
            "secret_hash": hashed_secret,
            "created_at": datetime.now(),
            "active": True
        }
        
        return api_key, secret_key
    
    def validate_api_key(self, api_key: str, secret_key: str) -> bool:
        if api_key not in self.api_keys:
            return False
        
        stored_data = self.api_keys[api_key]
        if not stored_data.get("active", False):
            return False
        
        hashed_input = self.hash_secret(secret_key)
        return hashed_input == stored_data["secret_hash"]
    
    def get_api_key_info(self, api_key: str) -> Optional[APIKeyInfo]:
        if api_key not in self.api_keys:
            return None
        
        data = self.api_keys[api_key]
        return APIKeyInfo(
            api_key=api_key,
            name=data["name"],
            created_at=data["created_at"],
            description=data.get("description")
        )
    
    def list_api_keys(self) -> list[APIKeyInfo]:
        return [
            APIKeyInfo(
                api_key=api_key,
                name=data["name"],
                created_at=data["created_at"],
                description=data.get("description")
            )
            for api_key, data in self.api_keys.items()
            if data.get("active", False)
        ]
    
    def revoke_api_key(self, api_key: str) -> bool:
        if api_key in self.api_keys:
            self.api_keys[api_key]["active"] = False
            return True
        return False
