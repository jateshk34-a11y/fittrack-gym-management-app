import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi import HTTPException, status

# Locate .env: look in current folder first, then parent project directory
env_path = Path(__file__).resolve().parent / ".env"
if not env_path.exists():
    env_path = Path(__file__).resolve().parent.parent / ".env"

load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or os.getenv("SUPABASE_ANON_KEY")

_supabase_client: Client | None = None

def get_supabase_client() -> Client:
    """
    Returns an initialized Supabase client singleton.
    Raises HTTPException if environment variables are missing or default placeholders.
    """
    global _supabase_client

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase credentials missing. Please set SUPABASE_URL and SUPABASE_KEY in .env"
        )

    if "YOUR_SUPABASE" in SUPABASE_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SUPABASE_KEY is still a placeholder. Please replace it with your actual Supabase key in .env"
        )

    if _supabase_client is None:
        try:
            _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to initialize Supabase client: {str(e)}"
            )

    return _supabase_client
