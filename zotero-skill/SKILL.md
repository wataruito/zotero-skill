---
name: zotero-skill
description: Manage and search your Zotero research library. Use this skill whenever the user wants to add papers by DOI, search their library for papers, list papers, or get details about specific papers. Supports searching by keyword, adding papers with tags, and displaying library contents. Whenever the user mentions Zotero, papers, DOI, research library management, or wants to add citations, use this skill to help them interact with their Zotero library programmatically.
compatibility: Requires Python 3.11+, pyzotero, requests, python-dotenv installed. Zotero API credentials (.env file) must be present.
---

# Zotero Manager Skill

Manage your Zotero research library through Claude. This skill enables you to add papers by DOI, search your library by keyword, view your papers, and retrieve detailed information about specific papers. The `zotero-skill/` folder can be added as a Chat skill in Claude.ai, enabling Zotero library management directly from the chat interface.

## What This Skill Does

The Zotero Manager skill lets you interact with your Zotero library programmatically. You can:

- **Add papers by DOI**: Provide a DOI and the skill fetches the paper metadata from Crossref and adds it to your Zotero library with optional tags
- **Search your library**: Find papers by keyword, searching across titles and tags
- **Search by author**: Find papers by author name
- **List papers**: View papers in your library with full metadata (title, DOI, date, tags, and Zotero URL)
- **Get paper details**: Retrieve complete information about a specific paper including abstract and publication details

## How to Use

Simply describe what you want to do with your Zotero library in natural language. Here are some examples:

**Adding papers:**
- "Add the paper with DOI 10.1038/nature12373 to my library"
- "Add these papers: 10.1016/j.cbb.2023.108741 and 10.1038/s41586-026-10327-8 with tags 'machine-learning' and 'neuroscience'"

**Searching papers:**
- "Show me all papers about tracking in my library"
- "Find papers tagged with 'social behavior'"
- "Search for papers related to deep learning"

**Searching by author:**
- "Find all papers by Smith in my library"
- "Show me papers authored by Yoshua Bengio"

**Viewing your library:**
- "List the 20 most recent papers in my library"
- "Show me all papers I have"

**Getting details:**
- "Give me the full details of the paper with DOI 10.1038/nature12373"
- "What information do I have about this paper?"

## Implementation Notes

The skill runs Python commands that call the `zotero_manager.py` script. It supports two environments:

### Claude Code (Recommended)
- Automatically reads `.env` file with `ZOTERO_USER_ID` and `ZOTERO_API_KEY`
- No additional setup needed
- Full functionality enabled

### Claude.ai
- Set environment variables before using the skill:
  ```bash
  export ZOTERO_USER_ID="your-user-id"
  export ZOTERO_API_KEY="your-api-key"
  ```
- Or configure in your system environment
- Full functionality enabled

Both environments require:
- Python 3.11+ with pyzotero, requests, and python-dotenv installed
- An active Zotero account with API access

The skill automatically:
- Cleans up DOI formatting (removes URLs if provided)
- Fetches complete metadata from Crossref API
- Adds authors, publication info, and dates automatically
- Returns results in JSON format for easy processing

## Output Format

All results are returned as JSON data containing:

- **For list/search/author**: Array of papers with title, DOI, date, tags, and `zotero_url` (opens item in Zotero desktop)
- **For add**: Confirmation message with the added paper's title and key
- **For details**: Complete metadata including abstract, publication title, tags, and `zotero_url`

The skill formats and presents this data clearly in your conversation.

## How to Execute

1. The skill will parse your request and map it to one of these commands:
   - `search <keyword>` - Search library by keyword
   - `author <name>` - Search library by author name
   - `list [limit]` - List papers (default 20)
   - `details <DOI>` - Get paper details
   - `add <DOI> [tags]` - Add paper by DOI

2. Execute from the working directory where `.env` file exists (typically `zotero-skill/`)

3. The script will output JSON results that are parsed and presented to you

Example execution:
```bash
cd zotero-skill  # Move to the zotero-skill folder
conda activate zotero-env
python zotero-skill/scripts/zotero_manager.py search tracking
```
