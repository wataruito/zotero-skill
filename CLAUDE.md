# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Environment Setup

**Conda environment**: `zotero-env` (Python 3.11)

```bash
conda activate zotero-env
```

Required packages: `pyzotero`, `requests`, `python-dotenv`

Credentials are managed via `.env` file (`ZOTERO_USER_ID`, `ZOTERO_API_KEY`). `.env` is listed in `.gitignore` and must not be included in the repository.

## Common Commands

```bash
cd zotero-skill  # Move to the zotero-skill folder
conda activate zotero-env

# Search papers
python zotero-skill/scripts/zotero_manager.py search "machine learning"

# Search by author
python zotero-skill/scripts/zotero_manager.py author "Smith"

# List papers (number of items can be specified)
python zotero-skill/scripts/zotero_manager.py list 20

# Paper details (including abstract)
python zotero-skill/scripts/zotero_manager.py details "10.1038/nature12373"

# Add paper by DOI (tags are comma-separated)
python zotero-skill/scripts/zotero_manager.py add "10.1038/nature12373" "neuroscience,behavior"
```

## Architecture

### Main script: `zotero-skill/scripts/zotero_manager.py`

The `ZoteroManager` class operates both Zotero API (pyzotero) and Crossref API:

- **DOI add flow**: Crossref API → fetch metadata → register in Zotero via pyzotero → tag
- **Search**: Uses Zotero API server-side search via `zot.items(q=keyword)`, returning all matching results
- **Author search**: Server-side search + client-side filter by author name
- **Output format**: All commands output JSON to stdout; includes `zotero_url` (`zotero://select/library/items/<key>`) in all results

### Claude skill: `zotero-skill/`

`SKILL.md` is the Claude.ai skill definition file. The skill calls `scripts/zotero_manager.py` via CLI.

## Important Limitations

- `search_by_keyword()` uses Zotero API server-side search via `zot.items(q=keyword)`
- `search_by_author()` uses server-side search + client-side filter by author name
- `get_item_details()` uses Zotero API server-side search via `zot.items(q=doi)` and matches by DOI
- All results include `zotero_url` (`zotero://select/library/items/<key>`)
- DOI input is automatically cleaned (URL prefix removal)
- All authors are registered
