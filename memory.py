from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY

_client = create_client(SUPABASE_URL, SUPABASE_KEY)

def save_message(role: str, content: str):
    _client.table("conversations").insert({"role": role, "content": content}).execute()

def get_history(limit: int = 30) -> list:
    result = (
        _client.table("conversations")
        .select("role, content")
        .order("timestamp", desc=False)
        .limit(limit)
        .execute()
    )
    return result.data or []

def clear_history():
    _client.table("conversations").delete().neq("id", 0).execute()
