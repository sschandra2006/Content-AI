"""
Symmetric Credential Encryption for ContentAI Account Storage.
Uses Fernet (AES-128-CBC + HMAC-SHA256) to ensure API keys and passwords
are never stored as plaintext on disk.
"""
import base64
import hashlib
from cryptography.fernet import Fernet
from config import settings


def _get_fernet_key(secret: str) -> bytes:
    """Derives a deterministic 32-byte Fernet-compatible URL-safe base64 key."""
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


class CredentialCrypto:
    """Encrypts and decrypts sensitive account credentials."""

    def __init__(self, secret: str = settings.secret_key):
        key = _get_fernet_key(secret)
        self.cipher = Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypts a plaintext string into a base64 ciphertext string."""
        if not plaintext:
            return ""
        return self.cipher.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        """Decrypts a base64 ciphertext string back to plaintext."""
        if not ciphertext:
            return ""
        try:
            return self.cipher.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except Exception as e:
            raise ValueError(f"Failed to decrypt credentials with provided secret key: {e}") from e
