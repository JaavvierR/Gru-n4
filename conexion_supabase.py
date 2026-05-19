import os

from dotenv import load_dotenv
from supabase import Client, create_client


load_dotenv()


def obtener_cliente_supabase(use_secret_key: bool = False) -> Client:
    url = os.getenv("SUPABASE_URL")
    key_name = "SUPABASE_SECRET_KEY" if use_secret_key else "SUPABASE_PUBLISHABLE_KEY"
    key = os.getenv(key_name)

    if not url:
        raise ValueError("Falta SUPABASE_URL en el archivo .env")

    if not key:
        raise ValueError(f"Falta {key_name} en el archivo .env")

    return create_client(url, key)
