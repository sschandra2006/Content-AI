"""
Account Health and Rate-Limit Monitor.
Tests connectivity, verifies session cookies, inspects token expiration,
and ensures accounts do not exceed daily velocity ceilings.
"""
import time
from typing import Dict, Any
import logging

from content_ai.accounts.models import AccountProfile, AccountStatus

logger = logging.getLogger(__name__)


class AccountHealthMonitor:
    """Verifies operational viability of social media accounts."""

    @classmethod
    def check_health(cls, account: AccountProfile) -> Dict[str, Any]:
        """Evaluates health status, expiration, and rate limits."""
        now = time.time()
        issues = []
        creds = account.credentials

        # 1. Rate-limit status
        if account.is_rate_limited():
            remaining_sec = max(0, int((account.rate_limit_reset_at or now) - now))
            issues.append(f"Account is rate-limited for another {remaining_sec}s.")

        # 2. Token expiration
        if creds.token_expires_at and creds.token_expires_at < now:
            account.status = AccountStatus.EXPIRED
            issues.append("Access token has expired. Re-authentication required.")

        # 3. Daily velocity cap
        if account.posts_published_today >= account.daily_post_limit:
            issues.append(f"Daily publication limit reached ({account.posts_published_today}/{account.daily_post_limit}).")

        # 4. Credential completeness
        has_auth = bool(creds.access_token or creds.api_key or (creds.username and creds.password) or creds.session_data)
        if not has_auth:
            account.status = AccountStatus.PENDING_AUTH
            issues.append("Missing credentials or auth tokens.")

        healthy = len(issues) == 0 and account.status == AccountStatus.ACTIVE
        account.last_health_check = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        return {
            "account_id": account.id,
            "handle": account.handle,
            "platform": account.platform.value,
            "status": account.status.value,
            "healthy": healthy,
            "issues": issues,
            "posts_today": account.posts_published_today,
            "daily_limit": account.daily_post_limit
        }
