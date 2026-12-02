"""
Encrypted Persistent Storage for Multi-Account Profiles.
Persists accounts as an encrypted JSON ledger in storage/accounts/accounts.enc.
"""
from pathlib import Path
from typing import List, Dict, Optional, Union
import json

from config import settings
from content_ai.accounts.models import AccountProfile, SocialPlatform
from content_ai.accounts.crypto import CredentialCrypto


class EncryptedAccountStore:
    """Manages encrypted on-disk account serialization and retrieval."""

    def __init__(self, store_path: Optional[Union[Path, str]] = None, secret_key: str = settings.secret_key):
        target = store_path or (settings.accounts_dir / "accounts.enc")
        self.store_file = Path(target).resolve()
        self.crypto = CredentialCrypto(secret_key)
        self.store_file.parent.mkdir(parents=True, exist_ok=True)

    def _load_raw_dict(self) -> Dict[str, Dict]:
        """Loads and decrypts raw accounts dictionary."""
        if not self.store_file.exists() or self.store_file.stat().st_size == 0:
            return {}
        try:
            encrypted_data = self.store_file.read_text(encoding="utf-8").strip()
            if not encrypted_data:
                return {}
            decrypted_json = self.crypto.decrypt(encrypted_data)
            return json.loads(decrypted_json)
        except Exception:
            return {}

    def _save_raw_dict(self, accounts_dict: Dict[str, Dict]) -> None:
        """Encrypts and writes accounts dictionary to disk."""
        serialized = json.dumps(accounts_dict, indent=2)
        encrypted = self.crypto.encrypt(serialized)
        self.store_file.write_text(encrypted, encoding="utf-8")

    def get_all(self) -> List[AccountProfile]:
        """Returns all configured account profiles."""
        raw = self._load_raw_dict()
        accounts = []
        for item in raw.values():
            try:
                accounts.append(AccountProfile.model_validate(item))
            except Exception:
                continue
        return accounts

    def get_by_id(self, account_id: str) -> Optional[AccountProfile]:
        """Finds an account by its unique identifier."""
        raw = self._load_raw_dict()
        if account_id in raw:
            return AccountProfile.model_validate(raw[account_id])
        return None

    def get_by_handle(self, handle: str, platform: Optional[SocialPlatform] = None) -> Optional[AccountProfile]:
        """Finds an account by handle and optional platform."""
        clean_handle = handle.lower().strip()
        for acc in self.get_all():
            if acc.handle.lower().strip() == clean_handle:
                if platform is None or acc.platform == platform:
                    return acc
        return None

    def save(self, account: AccountProfile) -> None:
        """Inserts or updates an account profile in encrypted storage."""
        raw = self._load_raw_dict()
        raw[account.id] = account.model_dump(mode="json")
        self._save_raw_dict(raw)

    def delete(self, account_id: str) -> bool:
        """Removes an account from storage."""
        raw = self._load_raw_dict()
        if account_id in raw:
            del raw[account_id]
            self._save_raw_dict(raw)
            return True
        return False
