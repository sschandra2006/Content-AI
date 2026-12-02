"""
Tests for ContentAI Multi-Account Management & AES Credential Encryption.
"""
import pytest
from content_ai.accounts.crypto import CredentialCrypto
from content_ai.accounts.models import SocialPlatform, AccountStatus
from content_ai.accounts.manager import AccountManager


def test_credential_encryption():
    crypto = CredentialCrypto(secret="test_secret_key_12345")
    raw = "MySuperSecretPassword#2026"
    enc = crypto.encrypt(raw)

    assert enc != raw
    assert len(enc) > 20
    dec = crypto.decrypt(enc)
    assert dec == raw


def test_credential_empty_handling():
    crypto = CredentialCrypto()
    assert crypto.encrypt("") == ""
    assert crypto.decrypt("") == ""


def test_register_and_retrieve_account(account_mgr: AccountManager):
    acc = account_mgr.register_account(
        platform=SocialPlatform.INSTAGRAM,
        handle="@ai_creator_pro",
        display_name="AI Creator Pro",
        username="ai_creator_pro",
        password="super_secret_password",
        daily_limit=4
    )

    assert acc.id.startswith("acc_instagram_")
    assert acc.handle == "@ai_creator_pro"
    assert acc.platform == SocialPlatform.INSTAGRAM
    assert acc.daily_post_limit == 4
    assert acc.status == AccountStatus.ACTIVE

    # Check store persistence & credential encryption
    retrieved = account_mgr.get_account(acc.id)
    assert retrieved is not None
    assert retrieved.handle == "@ai_creator_pro"
    # Password should be decrypted cleanly upon retrieval
    assert retrieved.credentials.password == "super_secret_password"


def test_account_update_existing_handle(account_mgr: AccountManager):
    acc1 = account_mgr.register_account(
        platform=SocialPlatform.TIKTOK,
        handle="@trendmaster",
        daily_limit=3
    )
    acc2 = account_mgr.register_account(
        platform=SocialPlatform.TIKTOK,
        handle="@trendmaster",
        display_name="Updated Display Name",
        daily_limit=7
    )

    assert acc1.id == acc2.id
    assert acc2.display_name == "Updated Display Name"
    assert acc2.daily_post_limit == 7


def test_list_accounts_filtering(account_mgr: AccountManager):
    account_mgr.register_account(platform=SocialPlatform.INSTAGRAM, handle="@insta1")
    account_mgr.register_account(platform=SocialPlatform.INSTAGRAM, handle="@insta2")
    account_mgr.register_account(platform=SocialPlatform.TIKTOK, handle="@tiktok1")

    all_accs = account_mgr.list_accounts()
    assert len(all_accs) == 3

    insta_accs = account_mgr.list_accounts(platform=SocialPlatform.INSTAGRAM)
    assert len(insta_accs) == 2

    tiktok_accs = account_mgr.list_accounts(platform=SocialPlatform.TIKTOK)
    assert len(tiktok_accs) == 1


def test_account_health_and_rate_limits(account_mgr: AccountManager):
    acc = account_mgr.register_account(
        platform=SocialPlatform.INSTAGRAM,
        handle="@daily_poster",
        daily_limit=2
    )

    # Initial state
    assert not acc.is_rate_limited()
    assert acc.posts_published_today == 0

    # Record 2 posts
    account_mgr.record_publication(acc.id)
    account_mgr.record_publication(acc.id)

    updated = account_mgr.get_account(acc.id)
    assert updated.posts_published_today == 2
    assert updated.is_rate_limited()

    # Health check
    reports = account_mgr.check_all_health()
    assert len(reports) == 1
    assert reports[0]["healthy"] is False  # rate limit hit


def test_remove_account(account_mgr: AccountManager):
    acc = account_mgr.register_account(platform=SocialPlatform.TWITTER, handle="@techdaily")
    assert account_mgr.get_account(acc.id) is not None

    removed = account_mgr.remove_account(acc.id)
    assert removed is True
    assert account_mgr.get_account(acc.id) is None
