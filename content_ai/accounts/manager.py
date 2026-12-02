"""
Master Multi-Account Manager for ContentAI.
Provides high-level APIs for account registration, credential updates,
active account discovery, health checking, and rate-limit auditing.
"""
from typing import List, Optional, Dict, Any, Union
import uuid
import time
import logging

from content_ai.accounts.models import AccountProfile, SocialPlatform, AccountStatus, AccountCredentials
from content_ai.accounts.store import EncryptedAccountStore
from content_ai.accounts.health import AccountHealthMonitor

logger = logging.getLogger(__name__)


class AccountManager:
    """Facade for managing multiple creator and brand social accounts."""

    def __init__(self, store: Optional[EncryptedAccountStore] = None):
        self.store = store or EncryptedAccountStore()
        self.health_monitor = AccountHealthMonitor()

    def register_account(
        self,
        platform: Union[SocialPlatform, str],
        handle: str,
        display_name: str = "",
        username: Optional[str] = None,
        password: Optional[str] = None,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        session_data: Optional[Dict[str, Any]] = None,
        daily_limit: int = 5,
        tags: Optional[List[str]] = None
    ) -> AccountProfile:
        """Registers a new account profile and persists it in encrypted storage."""
        plt = platform if isinstance(platform, SocialPlatform) else SocialPlatform(platform)
        clean_handle = handle if handle.startswith("@") else f"@{handle}"

        existing = self.store.get_by_handle(clean_handle, platform=plt)
        account_id = existing.id if existing else f"acc_{plt.value}_{uuid.uuid4().hex[:8]}"

        creds = AccountCredentials(
            username=username,
            password=password,
            access_token=access_token,
            refresh_token=refresh_token,
            api_key=api_key,
            api_secret=api_secret,
            session_data=session_data
        )

        account = AccountProfile(
            id=account_id,
            platform=plt,
            handle=clean_handle,
            display_name=display_name or clean_handle.lstrip("@"),
            credentials=creds,
            daily_post_limit=daily_limit,
            tags=tags or []
        )

        self.store.save(account)
        logger.info(f"Registered account: {account.handle} ({account.platform.value}) -> {account.id}")
        return account

    def list_accounts(
        self,
        platform: Optional[Union[SocialPlatform, str]] = None,
        active_only: bool = False
    ) -> List[AccountProfile]:
        """Lists accounts, optionally filtering by platform or active status."""
        plt = SocialPlatform(platform) if platform else None
        accounts = self.store.get_all()

        results = []
        for acc in accounts:
            if plt and acc.platform != plt:
                continue
            if active_only and acc.status != AccountStatus.ACTIVE:
                continue
            results.append(acc)
        return results

    def get_account(self, account_id: str) -> Optional[AccountProfile]:
        """Retrieves account by ID."""
        return self.store.get_by_id(account_id)

    def get_account_by_handle(self, handle: str, platform: Optional[Union[SocialPlatform, str]] = None) -> Optional[AccountProfile]:
        """Retrieves account by handle and platform."""
        plt = SocialPlatform(platform) if platform else None
        return self.store.get_by_handle(handle, plt)

    def get_active_account_for_platform(self, platform: Union[SocialPlatform, str]) -> Optional[AccountProfile]:
        """Selects the best available active account for publication on a platform."""
        active = self.list_accounts(platform=platform, active_only=True)
        # Select account with fewest posts today that has not reached limit
        available = [a for a in active if a.posts_published_today < a.daily_post_limit and not a.is_rate_limited()]
        if not available:
            return None
        available.sort(key=lambda a: a.posts_published_today)
        return available[0]

    def record_publication(self, account_id: str) -> None:
        """Records a successful publication, updating velocity counters."""
        account = self.get_account(account_id)
        if account:
            account.posts_published_today += 1
            account.last_post_time = time.time()
            self.store.save(account)

    def mark_rate_limited(self, account_id: str, duration_sec: float = 3600.0) -> None:
        """Flags an account as temporarily rate-limited."""
        account = self.get_account(account_id)
        if account:
            account.status = AccountStatus.RATE_LIMITED
            account.rate_limit_reset_at = time.time() + duration_sec
            self.store.save(account)

    def check_all_health(self) -> List[Dict[str, Any]]:
        """Audits health across all configured accounts."""
        accounts = self.list_accounts()
        reports = []
        for acc in accounts:
            report = self.health_monitor.check_health(acc)
            self.store.save(acc)
            reports.append(report)
        return reports

    def remove_account(self, account_id: str) -> bool:
        """Removes an account from storage."""
        return self.store.delete(account_id)
