import hashlib
import hmac
import secrets

from passlib.context import CryptContext

print("=== bcrypt (passlib) ===")
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

password = "my-super-secret-password"
hashed = pwd_ctx.hash(password)
print(f"  hash:   {hashed}")
print(f"  verify: {pwd_ctx.verify(password, hashed)}")  # True
print(f"  wrong:  {pwd_ctx.verify('wrong-pass', hashed)}")  # False

print("\n=== secrets ===")
token_hex = secrets.token_hex(32)  # 64 hex chars
token_url = secrets.token_urlsafe(32)  # URL-safe base64
token_bytes = secrets.token_bytes(16)  # raw bytes
otp = secrets.randbelow(1_000_000)  # 6-digit OTP

print(f"  token_hex:    {token_hex}")
print(f"  token_urlsafe:{token_url}")
print(f"  OTP:          {otp:06d}")

a = "secret-token-abc"
b = "secret-token-abc"
print(f"  compare_digest: {secrets.compare_digest(a, b)}")

print("\n=== hashlib ===")
data = b"important data"
sha256 = hashlib.sha256(data).hexdigest()
sha512 = hashlib.sha512(data).hexdigest()
md5 = hashlib.md5(data).hexdigest()  # не используй для паролей!

print(f"  SHA256: {sha256}")
print(f"  SHA512: {sha512[:40]}...")
print(f"  MD5:    {md5}")


def hash_file(path: str, algorithm: str = "sha256") -> str:
    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


print("\n=== HMAC ===")
secret_key = b"my-webhook-secret"
payload = b'{"event": "user.created", "user_id": 42}'

signature = hmac.new(secret_key, payload, hashlib.sha256).hexdigest()
print(f"  signature: {signature}")


def verify_webhook(payload: bytes, signature: str, key: bytes) -> bool:
    expected = hmac.new(key, payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


print(f"  valid:   {verify_webhook(payload, signature, secret_key)}")
print(f"  tampered:{verify_webhook(b'tampered', signature, secret_key)}")

try:
    import bcrypt

    print("\n=== bcrypt (native) ===")
    pw = b"raw-password"
    salt = bcrypt.gensalt(rounds=12)
    hashed_bc = bcrypt.hashpw(pw, salt)
    print(f"  check: {bcrypt.checkpw(pw, hashed_bc)}")
except ImportError:
    pass
