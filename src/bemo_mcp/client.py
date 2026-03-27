"""HTTP client for the Bemo API."""

import httpx
from typing import Any

BASE_URL = "https://api.bemo.dev"


class BemoClient:
    """Thin wrapper around the Bemo REST API."""

    def __init__(self, api_key: str, base_url: str = BASE_URL):
        self.base_url = base_url.rstrip("/")
        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict:
        """Send an HTTP request and return the JSON response."""
        async with httpx.AsyncClient(headers=self._headers, timeout=30) as client:
            resp = await client.request(method, self._url(path), **kwargs)
            resp.raise_for_status()
            return resp.json()

    # -- Social Accounts --

    async def list_social_accounts(self, connected_account_id: str | None = None) -> dict:
        params = {}
        if connected_account_id:
            params["connected_account_id"] = connected_account_id
        return await self._request("GET", "/v1/social-accounts", params=params)

    async def disconnect_social_account(self, account_id: str) -> dict:
        return await self._request("DELETE", f"/v1/social-accounts/{account_id}")

    # -- Connected Accounts --

    async def list_connected_accounts(self, page: int = 1, limit: int = 20) -> dict:
        return await self._request("GET", "/v1/connected-accounts", params={"page": page, "limit": limit})

    async def get_connected_account(self, account_id: str) -> dict:
        return await self._request("GET", f"/v1/connected-accounts/{account_id}")

    async def create_connected_account(self, external_id: str, label: str = "", metadata: dict | None = None) -> dict:
        body: dict[str, Any] = {"external_id": external_id}
        if label:
            body["label"] = label
        if metadata:
            body["metadata"] = metadata
        return await self._request("POST", "/v1/connected-accounts", json=body)

    async def update_connected_account(self, account_id: str, label: str = "", metadata: dict | None = None) -> dict:
        body: dict[str, Any] = {}
        if label:
            body["label"] = label
        if metadata:
            body["metadata"] = metadata
        return await self._request("PUT", f"/v1/connected-accounts/{account_id}", json=body)

    async def delete_connected_account(self, account_id: str) -> dict:
        return await self._request("DELETE", f"/v1/connected-accounts/{account_id}")

    # -- Posts --

    async def list_posts(self, status: str = "", connected_account_id: str = "", page: int = 1, limit: int = 20) -> dict:
        params: dict[str, Any] = {"page": page, "limit": limit}
        if status:
            params["status"] = status
        if connected_account_id:
            params["connected_account_id"] = connected_account_id
        return await self._request("GET", "/v1/posts", params=params)

    async def get_post(self, post_id: str) -> dict:
        return await self._request("GET", f"/v1/posts/{post_id}")

    async def create_post(
        self,
        connected_account_id: str,
        content: str,
        social_account_ids: list[str],
        scheduled_for: str = "",
        media_items: list[dict] | None = None,
        metadata: dict | None = None,
    ) -> dict:
        body: dict[str, Any] = {
            "connected_account_id": connected_account_id,
            "content": content,
            "social_account_ids": social_account_ids,
        }
        if scheduled_for:
            body["scheduledFor"] = scheduled_for
        if media_items:
            body["mediaItems"] = media_items
        if metadata:
            body["metadata"] = metadata
        return await self._request("POST", "/v1/posts", json=body)

    async def update_post(
        self,
        post_id: str,
        content: str = "",
        scheduled_for: str = "",
        social_account_ids: list[str] | None = None,
        media_items: list[dict] | None = None,
        metadata: dict | None = None,
    ) -> dict:
        body: dict[str, Any] = {}
        if content:
            body["content"] = content
        if scheduled_for:
            body["scheduledFor"] = scheduled_for
        if social_account_ids:
            body["social_account_ids"] = social_account_ids
        if media_items:
            body["mediaItems"] = media_items
        if metadata:
            body["metadata"] = metadata
        return await self._request("PUT", f"/v1/posts/{post_id}", json=body)

    async def delete_post(self, post_id: str) -> dict:
        return await self._request("DELETE", f"/v1/posts/{post_id}")

    async def publish_post(self, post_id: str) -> dict:
        return await self._request("POST", f"/v1/posts/{post_id}/publish")

    async def retry_post(self, post_id: str) -> dict:
        return await self._request("POST", f"/v1/posts/{post_id}/retry")

    async def retry_all_failed(self) -> dict:
        return await self._request("POST", "/v1/posts/retry-all-failed")

    # -- Webhooks --

    async def list_webhooks(self) -> dict:
        return await self._request("GET", "/v1/webhooks")

    async def create_webhook(self, url: str, events: list[str]) -> dict:
        return await self._request("POST", "/v1/webhooks", json={"url": url, "events": events})

    async def delete_webhook(self, webhook_id: str) -> dict:
        return await self._request("DELETE", f"/v1/webhooks/{webhook_id}")

    # -- API Keys --

    async def list_api_keys(self) -> dict:
        return await self._request("GET", "/v1/api-keys")

    async def create_api_key(self, name: str, scopes: list[str] | None = None) -> dict:
        body: dict[str, Any] = {"name": name}
        if scopes:
            body["scopes"] = scopes
        return await self._request("POST", "/v1/api-keys", json=body)

    async def revoke_api_key(self, key_id: str) -> dict:
        return await self._request("DELETE", f"/v1/api-keys/{key_id}")
