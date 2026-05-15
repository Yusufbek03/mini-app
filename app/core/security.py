import hmac
import hashlib
import urllib.parse
from app.core.config import settings

def validate_init_data(init_data: str) -> bool:
    if not init_data:
        return False
        
    try:
        parsed = dict(urllib.parse.parse_qsl(init_data))
        hash_received = parsed.pop("hash", None)
        if not hash_received:
            return False
            
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
        
        # In TMA, the secret key is derived from the bot token
        secret = hmac.new(b"WebAppData", settings.BOT_TOKEN.encode(), hashlib.sha256).digest()
        hash_expected = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()
        
        return hmac.compare_digest(hash_received, hash_expected)
    except Exception:
        return False
