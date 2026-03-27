"""Bemo MCP server - exposes Bemo API as MCP tools for Claude Desktop."""

import json
import os
from datetime import datetime, timedelta, timezone

from mcp.server.fastmcp import FastMCP

from .client import BemoClient

mcp = FastMCP("bemo")


def _get_client() -> BemoClient:
    """Create a BemoClient from the BEMO_API_KEY env var."""
    api_key = os.environ.get("BEMO_API_KEY", "")
    if not api_key:
        raise ValueError("BEMO_API_KEY environment variable is required")
    base_url = os.environ.get("BEMO_API_URL", "https://api.bemo.dev")
    return BemoClient(api_key, base_url)


def _format(data: dict) -> str:
    """Format API response as readable JSON."""
    return json.dumps(data, indent=2, default=str)


# ── Social Accounts ─────────────────────────────────────────────────────

@mcp.tool()
async def accounts_list(connected_account_id: str = "") -> str:
    """List all connected social media accounts. Returns platform, username, and account ID for each.
    Use this to find account IDs needed for creating posts.

    Args:
        connected_account_id: Optional. Filter by connected account ID.
    """
    client = _get_client()
    result = await client.list_social_accounts(connected_account_id or None)
    return _format(result)


@mcp.tool()
async def accounts_disconnect(account_id: str) -> str:
    """Disconnect a social media account. The account will no longer be used for publishing.

    Args:
        account_id: The social account ID to disconnect.
    """
    client = _get_client()
    result = await client.disconnect_social_account(account_id)
    return _format(result)


# ── Connected Accounts ──────────────────────────────────────────────────

@mcp.tool()
async def connected_accounts_list(page: int = 1, limit: int = 20) -> str:
    """List connected accounts (containers that group social accounts together).

    Args:
        page: Page number (default 1).
        limit: Items per page (default 20).
    """
    client = _get_client()
    result = await client.list_connected_accounts(page, limit)
    return _format(result)


@mcp.tool()
async def connected_accounts_get(account_id: str) -> str:
    """Get details of a connected account including its linked social accounts.

    Args:
        account_id: The connected account ID.
    """
    client = _get_client()
    result = await client.get_connected_account(account_id)
    return _format(result)


@mcp.tool()
async def connected_accounts_create(external_id: str, label: str = "") -> str:
    """Create a new connected account.

    Args:
        external_id: Your unique identifier for this connected account.
        label: Optional friendly label.
    """
    client = _get_client()
    result = await client.create_connected_account(external_id, label)
    return _format(result)


@mcp.tool()
async def connected_accounts_delete(account_id: str) -> str:
    """Delete a connected account and deactivate all its social accounts.

    Args:
        account_id: The connected account ID to delete.
    """
    client = _get_client()
    result = await client.delete_connected_account(account_id)
    return _format(result)


# ── Posts ────────────────────────────────────────────────────────────────

@mcp.tool()
async def posts_list(status: str = "", connected_account_id: str = "", limit: int = 10) -> str:
    """List posts with optional filtering.

    Args:
        status: Filter by status: draft, scheduled, publishing, published, partial, failed. Empty for all.
        connected_account_id: Filter by connected account ID.
        limit: Max posts to return (default 10).
    """
    client = _get_client()
    result = await client.list_posts(status, connected_account_id, limit=limit)
    return _format(result)


@mcp.tool()
async def posts_get(post_id: str) -> str:
    """Get full details of a specific post including per-platform publishing status.

    Args:
        post_id: The post ID.
    """
    client = _get_client()
    result = await client.get_post(post_id)
    return _format(result)


@mcp.tool()
async def posts_create(
    connected_account_id: str,
    content: str,
    social_account_ids: str,
    is_draft: bool = False,
    publish_now: bool = False,
    schedule_minutes: int = 60,
    media_urls: str = "",
) -> str:
    """Create a social media post. Choose the correct mode based on user intent:

    - **DRAFT** (is_draft=true): Save for later, not published or scheduled.
    - **IMMEDIATE** (publish_now=true): Publish right now.
    - **SCHEDULED** (default): Schedule for future publication.

    Platform character limits: Twitter 280, Instagram 2200, Facebook 63206, TikTok 2200, LinkedIn 3000.

    Args:
        connected_account_id: Connected account that owns this post.
        content: The post text content.
        social_account_ids: Comma-separated social account IDs to publish to.
        is_draft: Set true to save as draft (not published, not scheduled).
        publish_now: Set true to publish immediately.
        schedule_minutes: Minutes from now to schedule (default 60). Only used when is_draft=false and publish_now=false.
        media_urls: Comma-separated media URLs (upload via /v1/media first).
    """
    client = _get_client()
    ids = [s.strip() for s in social_account_ids.split(",") if s.strip()]
    media_items = None
    if media_urls:
        media_items = [{"url": u.strip(), "type": "image"} for u in media_urls.split(",") if u.strip()]

    # Determine scheduling
    scheduled_for = ""
    if not is_draft and not publish_now:
        scheduled_for = (datetime.now(timezone.utc) + timedelta(minutes=schedule_minutes)).isoformat()

    result = await client.create_post(connected_account_id, content, ids, scheduled_for, media_items)

    # If publish_now, immediately trigger publishing
    if publish_now and "data" in result and "id" in result["data"]:
        publish_result = await client.publish_post(result["data"]["id"])
        return _format(publish_result)

    return _format(result)


@mcp.tool()
async def posts_publish(post_id: str) -> str:
    """Publish a draft post immediately. The post must be in draft status.

    Args:
        post_id: The post ID to publish.
    """
    client = _get_client()
    result = await client.publish_post(post_id)
    return _format(result)


@mcp.tool()
async def posts_cross_post(
    connected_account_id: str,
    content: str,
    social_account_ids: str,
    is_draft: bool = False,
    publish_now: bool = False,
    media_urls: str = "",
) -> str:
    """Post the same content to multiple platforms at once. This is a convenience wrapper
    that creates a single post targeting multiple social accounts.

    Args:
        connected_account_id: Connected account that owns this post.
        content: The post text content.
        social_account_ids: Comma-separated social account IDs (e.g. "id1,id2,id3").
        is_draft: Save as draft instead of publishing.
        publish_now: Publish immediately to all platforms.
        media_urls: Comma-separated media URLs to attach.
    """
    return await posts_create(
        connected_account_id=connected_account_id,
        content=content,
        social_account_ids=social_account_ids,
        is_draft=is_draft,
        publish_now=publish_now,
        schedule_minutes=60,
        media_urls=media_urls,
    )


@mcp.tool()
async def posts_update(post_id: str, content: str = "", scheduled_for: str = "") -> str:
    """Update an existing post. Only draft or scheduled posts can be updated.

    Args:
        post_id: The post ID to update.
        content: New content (leave empty to keep current).
        scheduled_for: New schedule time as ISO string (leave empty to keep current).
    """
    client = _get_client()
    result = await client.update_post(post_id, content, scheduled_for)
    return _format(result)


@mcp.tool()
async def posts_delete(post_id: str) -> str:
    """Delete a post permanently.

    Args:
        post_id: The post ID to delete.
    """
    client = _get_client()
    result = await client.delete_post(post_id)
    return _format(result)


@mcp.tool()
async def posts_retry(post_id: str) -> str:
    """Retry a failed post. Only works on posts with 'failed' or 'partial' status.
    Resets failed platform entries and reschedules for immediate publishing.

    Args:
        post_id: The ID of the failed post to retry.
    """
    client = _get_client()
    result = await client.retry_post(post_id)
    return _format(result)


@mcp.tool()
async def posts_list_failed(limit: int = 10) -> str:
    """List all failed posts that can be retried.

    Args:
        limit: Maximum number of posts to return (default 10).
    """
    client = _get_client()
    result = await client.list_posts(status="failed", limit=limit)
    return _format(result)


@mcp.tool()
async def posts_retry_all_failed() -> str:
    """Retry all failed posts at once. Reschedules all failed and partially failed posts."""
    client = _get_client()
    result = await client.retry_all_failed()
    return _format(result)


# ── Webhooks ─────────────────────────────────────────────────────────────

@mcp.tool()
async def webhooks_list() -> str:
    """List all webhook subscriptions."""
    client = _get_client()
    result = await client.list_webhooks()
    return _format(result)


@mcp.tool()
async def webhooks_create(url: str, events: str) -> str:
    """Create a webhook subscription.

    Available events: post.published, post.failed, post.partial,
    social_account.connected, social_account.disconnected, social_account.token_refreshed

    Args:
        url: HTTPS URL to receive webhook payloads.
        events: Comma-separated event types to subscribe to.
    """
    client = _get_client()
    event_list = [e.strip() for e in events.split(",") if e.strip()]
    result = await client.create_webhook(url, event_list)
    return _format(result)


@mcp.tool()
async def webhooks_delete(webhook_id: str) -> str:
    """Delete a webhook subscription.

    Args:
        webhook_id: The webhook ID to delete.
    """
    client = _get_client()
    result = await client.delete_webhook(webhook_id)
    return _format(result)


# ── API Keys ─────────────────────────────────────────────────────────────

@mcp.tool()
async def api_keys_list() -> str:
    """List all API keys. Full key values are never returned (only prefixes)."""
    client = _get_client()
    result = await client.list_api_keys()
    return _format(result)


@mcp.tool()
async def api_keys_create(name: str, scopes: str = "read,write") -> str:
    """Create a new API key. The full key is returned only once, store it securely.

    Args:
        name: A friendly name for this key.
        scopes: Comma-separated scopes: read, write, admin. Default: read,write.
    """
    client = _get_client()
    scope_list = [s.strip() for s in scopes.split(",") if s.strip()]
    result = await client.create_api_key(name, scope_list)
    return _format(result)


@mcp.tool()
async def api_keys_revoke(key_id: str) -> str:
    """Revoke an API key. It will immediately stop working.

    Args:
        key_id: The API key ID to revoke.
    """
    client = _get_client()
    result = await client.revoke_api_key(key_id)
    return _format(result)


def main():
    """Entry point for the MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
