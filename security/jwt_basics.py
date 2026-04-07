import secrets
from datetime import datetime, timedelta, timezone

from jose import ExpiredSignatureError, JWTError, jwt

SECRET_KEY = secrets.token_hex(32)
ALGORITHM = "HS256"
ACCESS_TTL = timedelta(minutes=15)
REFRESH_TTL = timedelta(days=7)


def create_token(payload: dict, ttl: timedelta) -> str:
    data = payload.copy()
    data["exp"] = datetime.now(timezone.utc) + ttl
    data["iat"] = datetime.now(timezone.utc)
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(user_id: int, role: str = "user") -> str:
    return create_token(
        {"sub": str(user_id), "role": role, "type": "access"}, ACCESS_TTL
    )


def create_refresh_token(user_id: int) -> str:
    return create_token({"sub": str(user_id), "type": "refresh"}, REFRESH_TTL)


def decode_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


def get_user_id(token: str) -> int | None:
    try:
        payload = decode_token(token)
        return int(payload["sub"])
    except JWTError:
        return None


def refresh_access_token(refresh_token: str) -> str:
    payload = decode_token(refresh_token)
    if payload.get("type") != "refresh":
        raise ValueError("Not a refresh token")
    return create_access_token(int(payload["sub"]))


print("=== Create tokens ===")
access = create_access_token(user_id=42, role="admin")
refresh = create_refresh_token(user_id=42)

print(f"  access:  {access[:40]}...")
print(f"  refresh: {refresh[:40]}...")

print("\n=== Decode ===")
payload = decode_token(access)
print(f"  sub:  {payload['sub']}")
print(f"  role: {payload['role']}")
print(f"  exp:  {datetime.fromtimestamp(payload['exp'], tz=timezone.utc)}")

print("\n=== get_user_id ===")
print(f"  user_id: {get_user_id(access)}")

print("\n=== Refresh ===")
new_access = refresh_access_token(refresh)
print(f"  new access: {new_access[:40]}...")

print("\n=== Error handling ===")

expired = create_token({"sub": "1"}, ttl=timedelta(seconds=-1))
try:
    decode_token(expired)
except ExpiredSignatureError:
    print("  ExpiredSignatureError: caught ✓")

tampered = access[:-4] + "xxxx"
try:
    decode_token(tampered)
except JWTError:
    print("  JWTError (bad signature): caught ✓")

try:
    refresh_access_token(access)
except ValueError as e:
    print(f"  ValueError: {e} ✓")

print("\n=== JWT structure ===")
parts = access.split(".")
print(f"  header:    {parts[0]}")
print(f"  payload:   {parts[1]}")
print(f"  signature: {parts[2][:20]}...")
