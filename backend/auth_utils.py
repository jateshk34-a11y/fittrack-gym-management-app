"""Token-based authentication and secure password hashing using bcrypt."""
import hashlib
import secrets
import string
from datetime import datetime, timedelta
from typing import Optional
import bcrypt

# In-memory token store: {token: {login_id, role, display_name, linked_id, expires_at}}
_token_store: dict = {}

def hash_password(password: str) -> str:
    """Hash a password securely using bcrypt with a salt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a stored hash.
    Supports bcrypt ($2a$, $2b$, $2y$) and falls back to SHA-256 for legacy seed records.
    """
    if not hashed_password or not plain_password:
        return False
    
    # Bcrypt verification
    if hashed_password.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        except Exception:
            return False
    
    # Legacy SHA-256 fallback (hex digest)
    sha_hash = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
    return sha_hash.lower() == hashed_password.lower()

def generate_token() -> str:
    """Generate a secure random 64-char hex token."""
    return secrets.token_hex(32)

def store_token(token: str, payload: dict, ttl_hours: int = 12):
    """Store a token with an expiry timestamp."""
    _token_store[token] = {
        **payload,
        "expires_at": datetime.utcnow() + timedelta(hours=ttl_hours)
    }

def verify_token(token: str) -> Optional[dict]:
    """Verify a token and return its payload, or None if invalid/expired."""
    entry = _token_store.get(token)
    if not entry:
        return None
    if datetime.utcnow() > entry["expires_at"]:
        del _token_store[token]
        return None
    return entry

def invalidate_token(token: str):
    """Remove a token upon logout."""
    _token_store.pop(token, None)

def generate_unique_member_login_id(supabase_client) -> str:
    """
    Scans all existing gym_users with prefix FZ-MEM- and determines
    the next available sequential ID to guarantee no duplicate key collision.
    """
    try:
        res = supabase_client.table("gym_users").select("login_id").ilike("login_id", "FZ-MEM-%").execute()
        existing_nums = set()
        for r in (res.data or []):
            val = r.get("login_id", "")
            if val.startswith("FZ-MEM-"):
                num_str = val[len("FZ-MEM-"):]
                try:
                    existing_nums.add(int(num_str))
                except ValueError:
                    pass
        
        next_num = max(existing_nums, default=0) + 1
        while next_num in existing_nums:
            next_num += 1
        
        return f"FZ-MEM-{next_num:03d}"
    except Exception:
        # Fallback to random sequence if query fails
        rand_suffix = secrets.randbelow(900) + 100
        return f"FZ-MEM-{rand_suffix:03d}"

def generate_unique_trainer_login_id(supabase_client) -> str:
    """
    Scans all existing gym_users with prefix FZ-TRN- and determines
    the next available sequential ID to guarantee no duplicate key collision.
    """
    try:
        res = supabase_client.table("gym_users").select("login_id").ilike("login_id", "FZ-TRN-%").execute()
        existing_nums = set()
        for r in (res.data or []):
            val = r.get("login_id", "")
            if val.startswith("FZ-TRN-"):
                num_str = val[len("FZ-TRN-"):]
                try:
                    existing_nums.add(int(num_str))
                except ValueError:
                    pass
        
        next_num = max(existing_nums, default=0) + 1
        while next_num in existing_nums:
            next_num += 1
        
        return f"FZ-TRN-{next_num:03d}"
    except Exception:
        rand_suffix = secrets.randbelow(900) + 100
        return f"FZ-TRN-{rand_suffix:03d}"

def generate_secure_password(length: int = 12) -> str:
    """
    Generate a high-entropy, readable, secure temporary password
    guaranteeing at least 1 uppercase, 1 lowercase, and 1 digit.
    """
    uppercase = string.ascii_uppercase.replace("O", "").replace("I", "") # avoid ambiguous chars
    lowercase = string.ascii_lowercase.replace("o", "").replace("l", "")
    digits = string.digits.replace("0", "").replace("1", "")
    all_chars = uppercase + lowercase + digits

    pw = [
        secrets.choice(uppercase),
        secrets.choice(lowercase),
        secrets.choice(digits),
        secrets.choice(uppercase),
    ]
    pw += [secrets.choice(all_chars) for _ in range(length - len(pw))]
    secrets.SystemRandom().shuffle(pw)
    return "".join(pw)
