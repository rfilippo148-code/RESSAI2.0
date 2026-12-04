from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from app.core import settings

passwords = PasswordHash.recommended()

def hash_password(password: str) -> str:
    if len(password) < 12:
        raise ValueError("La password deve contenere almeno 12 caratteri.")
    return passwords.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    try:
        return passwords.verify(password, hashed)
    except Exception:
        return False

def create_access_token(subject: str, token_version: int = 0) -> str:
    secret = settings.app_secret_key.get_secret_value()
    if len(secret) < 32:
        raise RuntimeError("APP_SECRET_KEY non configurata: autenticazione disabilitata.")
    now = datetime.now(timezone.utc)
    payload = {"sub": subject, "ver": token_version, "iat": now, "exp": now + timedelta(minutes=15), "type": "access"}
    return jwt.encode(payload, secret, algorithm="HS256")

def decode_access_token(token: str) -> dict:
    secret = settings.app_secret_key.get_secret_value()
    data = jwt.decode(token, secret, algorithms=["HS256"], options={"require": ["sub", "ver", "iat", "exp", "type"]})
    if data["type"] != "access":
        raise jwt.InvalidTokenError("Tipo token non valido.")
    return data
