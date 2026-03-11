# Zotero Manager Skill

A Claude skill for managing your Zotero research library through natural language. Add papers by DOI, search your library, list papers, and retrieve full details — all from Claude Code or Claude.ai chat.

## Features

| Command | Description |
|---|---|
| `add <DOI> [tags]` | Fetch metadata from Crossref and add a paper to Zotero with optional tags |
| `search <keyword>` | Search papers by keyword across titles and tags |
| `author <name>` | Search papers by author name |
| `list [limit]` | List recent papers with title, DOI, date, tags, and Zotero URL |
| `details <DOI>` | Get full details for a paper including abstract |

## Setup

### Requirements

- Python 3.11+
- Conda environment: `zotero-env`
- Packages: `pyzotero`, `requests`, `python-dotenv`
- An active Zotero account with API access

### Installation

```bash
conda activate zotero-env
pip install pyzotero requests python-dotenv
```

### Credentials

Create a `.env` file in the project root:

```
ZOTERO_USER_ID=your-user-id
ZOTERO_API_KEY=your-api-key
```

Get your credentials at [zotero.org/settings/keys](https://www.zotero.org/settings/keys).

## Usage

### As a Claude Chat Skill

The `zotero-skill/` folder can be added as a Chat skill in Claude.ai. Follow these steps:

1. **Create a zip file** of the `zotero-skill/` folder:
   On macOS/Linux:
   ```bash
   zip -r zotero-skill.zip zotero-skill/
   ```
   On Windows (PowerShell's Compress-Archive uses backslashes which may cause errors — use Python instead):
   ```powershell
   python -c "import zipfile, os; zf = zipfile.ZipFile('zotero-skill.zip', 'w', zipfile.ZIP_DEFLATED); [zf.write(os.path.join(r,f), os.path.join(r,f).replace(os.sep,'/')) for r,_,files in os.walk('zotero-skill') for f in files]; zf.close()"
   ```

2. **Upload to Claude.ai**:
   - Go to [claude.ai](https://claude.ai) and open **Settings**
   - Navigate to **Skills**
   - Click **Add Skill** and upload `zotero-skill.zip`
   - Claude will read `SKILL.md` as the skill definition

3. Once added, simply describe what you want in natural language. If credentials are not found, Claude will prompt you for your `ZOTERO_USER_ID` and `ZOTERO_API_KEY`.
   - "Add the paper with DOI 10.1038/nature12373 to my library with tags neuroscience, behavior"
   - "Search for papers about deep learning"
   - "List the 20 most recent papers"
   - "Show me the details of DOI 10.1038/nature12373"

### As a CLI Script

```bash
cd zotero-skill  # Move to the zotero-skill folder
conda activate zotero-env

# Add a paper by DOI (tags are comma-separated)
python zotero-skill/scripts/zotero_manager.py add "10.1038/nature12373" "neuroscience,behavior"

# Search papers by keyword
python zotero-skill/scripts/zotero_manager.py search "machine learning"

# Search papers by author
python zotero-skill/scripts/zotero_manager.py author "Smith"

# List papers (number of items can be specified)
python zotero-skill/scripts/zotero_manager.py list 20

# Get paper details including abstract
python zotero-skill/scripts/zotero_manager.py details "10.1038/nature12373"
```

## Architecture

- **`zotero-skill/SKILL.md`** — Claude.ai skill definition file
- **`zotero-skill/scripts/zotero_manager.py`** — Main script; `ZoteroManager` class handles both Zotero API (pyzotero) and Crossref API

### DOI Add Flow

1. Clean DOI input (strip URL prefixes)
2. Fetch metadata from Crossref API
3. Register item in Zotero via pyzotero
4. Apply tags

### Output

All commands output JSON to stdout.

## Limitations

- **Search scope**: `search` uses Zotero API server-side search, returning all matching results.
- **Author search**: `author` uses server-side search and filters results by matching author name client-side.
- **Details scope**: `details` uses Zotero API server-side search and matches by DOI.
- **Authors**: All authors are stored per paper.
- **DOI input**: Automatically cleaned (URL prefixes like `https://doi.org/` are removed).
- **Zotero URL**: All results include a `zotero://select/library/items/<key>` URL to open the item directly in Zotero desktop.
