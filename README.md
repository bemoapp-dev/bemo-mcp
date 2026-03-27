# Bemo MCP Server

Schedule social media posts directly from Claude Desktop using natural language.

Uses the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) to connect Claude Desktop with the [Bemo API](https://bemo.dev).

## What You Can Do

Ask Claude things like:

- "Post 'Hello world!' to Twitter"
- "Schedule a LinkedIn post for tomorrow at 9am"
- "Show my connected accounts"
- "Cross-post this to Twitter and LinkedIn"

## Setup

### 1. Install uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Get Your API Key

Go to [bemo.dev/dashboard/api-keys](https://bemo.dev/dashboard/api-keys) and create an API key.

### 3. Configure Claude Desktop

Open Claude Desktop settings, go to **Developer** > **Edit Config**, and add:

```json
{
  "mcpServers": {
    "bemo": {
      "command": "uvx",
      "args": ["bemo-mcp"],
      "env": {
        "BEMO_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

### 4. Restart Claude Desktop

Close and reopen Claude Desktop. The Bemo integration will be available immediately.

## Alternative: Using pip

```bash
pip install bemo-mcp
```

```json
{
  "mcpServers": {
    "bemo": {
      "command": "python",
      "args": ["-m", "bemo_mcp.server"],
      "env": {
        "BEMO_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

## Available Tools

| Tool | Description |
|------|-------------|
| `accounts_list` | List all connected social media accounts |
| `accounts_disconnect` | Disconnect a social account |
| `connected_accounts_list` | List connected accounts (groups of social accounts) |
| `connected_accounts_get` | Get connected account details |
| `connected_accounts_create` | Create a new connected account |
| `connected_accounts_delete` | Delete a connected account |
| `posts_list` | List posts (filter by status) |
| `posts_get` | Get post details |
| `posts_create` | Create a post (draft or scheduled) |
| `posts_publish` | Publish a draft post immediately |
| `posts_update` | Update a draft/scheduled post |
| `posts_delete` | Delete a post |
| `webhooks_list` | List webhook subscriptions |
| `webhooks_create` | Create a webhook |
| `webhooks_delete` | Delete a webhook |
| `api_keys_list` | List API keys |
| `api_keys_create` | Create a new API key |
| `api_keys_revoke` | Revoke an API key |

## Example Conversations

**Simple Post:**
> You: Post "Just launched our new feature!" to Twitter
> Claude: Created and published to Twitter (@yourhandle)

**Scheduled Post:**
> You: Schedule a LinkedIn post for tomorrow at 9am: "Excited to announce our Series A!"
> Claude: Scheduled for LinkedIn, publishing at 2025-01-15 09:00 UTC

**Cross-Posting:**
> You: Post "Big news coming soon..." to Twitter and LinkedIn
> Claude: Created post targeting both Twitter and LinkedIn

## Links

- [Bemo Dashboard](https://bemo.dev)
- [API Documentation](https://docs.bemo.dev)
- [Get API Key](https://bemo.dev/dashboard/api-keys)
- [SDKs](https://github.com/bemoapp-dev)
