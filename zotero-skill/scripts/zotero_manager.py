#!/usr/bin/env python3
"""Zotero library manager for Claude integration."""
import os
import sys
import json
from dotenv import load_dotenv
from pyzotero import Zotero
import requests
from typing import List, Dict, Optional

load_dotenv()

ZOTERO_USER_ID = os.getenv('ZOTERO_USER_ID')
ZOTERO_API_KEY = os.getenv('ZOTERO_API_KEY')

if not ZOTERO_USER_ID or not ZOTERO_API_KEY:
    print(
        "[!] Zotero API credentials not found.\n"
        "Set ZOTERO_USER_ID and ZOTERO_API_KEY in your .env file or environment.\n"
        "For more info: https://www.zotero.org/settings/keys"
    )
    raise ValueError("ZOTERO_USER_ID and ZOTERO_API_KEY must be set")


def _first(value, default=''):
    """Return first element if list, otherwise the value itself."""
    if isinstance(value, list):
        return value[0] if value else default
    return value or default


def _format_item(item: Dict) -> Dict:
    """Extract common fields from a Zotero item."""
    data = item['data']
    key = data.get('key', '')
    return {
        'title': data.get('title', 'No title'),
        'doi': data.get('DOI', 'N/A'),
        'date': data.get('date', 'N/A'),
        'url': data.get('url', 'N/A'),
        'zotero_url': f"zotero://select/library/items/{key}" if key else 'N/A',
        'tags': [tag.get('tag', '') for tag in data.get('tags', [])],
    }


class ZoteroManager:

    def __init__(self):
        self.zot = Zotero(ZOTERO_USER_ID, 'user', ZOTERO_API_KEY)
        self.crossref_api = "https://api.crossref.org/works"

    def add_by_doi(self, doi: str, tags: Optional[List[str]] = None) -> Dict:
        try:
            doi = doi.strip().replace("https://doi.org/", "").replace("doi.org/", "")

            response = requests.get(f"{self.crossref_api}/{doi}")
            response.raise_for_status()
            data = response.json()['message']

            item_data = {
                'itemType': 'journalArticle',
                'title': _first(data.get('title')),
                'url': f"https://doi.org/{doi}",
                'DOI': doi,
                'date': data.get('issued', {}).get('date-parts', [[None]])[0][0],
                'publicationTitle': _first(data.get('container-title')),
                'tags': [{'tag': tag} for tag in tags] if tags else [],
            }

            creators = [
                {
                    'creatorType': 'author',
                    'firstName': author.get('given', ''),
                    'lastName': author.get('family', ''),
                }
                for author in data.get('author', [])
            ]

            item_data['creators'] = creators
            response = self.zot.create_items([item_data])
            item_key = response['success'][0] if response['success'] else None

            return {
                'status': 'success',
                'doi': doi,
                'title': item_data['title'],
                'item_key': item_key,
                'message': f"Added: {item_data['title']}",
            }

        except requests.exceptions.HTTPError:
            return {'status': 'error', 'doi': doi, 'message': f"DOI not found: {doi}"}
        except Exception as e:
            return {'status': 'error', 'doi': doi, 'message': str(e)}

    def search_by_keyword(self, keyword: str) -> List[Dict]:
        try:
            items = self.zot.everything(self.zot.items(q=keyword))
            return [_format_item(item) for item in items]
        except Exception as e:
            return [{'error': str(e)}]

    def search_by_author(self, author: str) -> List[Dict]:
        try:
            items = self.zot.everything(self.zot.items(q=author, qmode='titleCreatorYear'))
            matched = []
            for item in items:
                creators = item['data'].get('creators', [])
                for c in creators:
                    full = f"{c.get('firstName', '')} {c.get('lastName', '')}".strip()
                    if author.lower() in full.lower() or author.lower() in c.get('lastName', '').lower():
                        matched.append(_format_item(item))
                        break
            return matched
        except Exception as e:
            return [{'error': str(e)}]

    def list_all_items(self, limit: int = 20) -> List[Dict]:
        try:
            items = self.zot.top(limit=limit)
            return [_format_item(item) for item in items]
        except Exception as e:
            return [{'error': str(e)}]

    def get_item_details(self, doi: str) -> Dict:
        try:
            items = self.zot.everything(self.zot.items(q=doi))
            for item in items:
                if item['data'].get('DOI', '').lower() == doi.lower():
                    data = item['data']
                    key = data.get('key', '')
                    return {
                        'status': 'success',
                        'title': data.get('title', ''),
                        'doi': data.get('DOI', ''),
                        'date': data.get('date', ''),
                        'url': data.get('url', ''),
                        'zotero_url': f"zotero://select/library/items/{key}" if key else 'N/A',
                        'abstract': data.get('abstractNote', ''),
                        'tags': [tag.get('tag', '') for tag in data.get('tags', [])],
                        'publication': data.get('publicationTitle', ''),
                    }
            return {'status': 'error', 'message': f"DOI {doi} not found in library"}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}


if __name__ == "__main__":
    manager = ZoteroManager()

    if len(sys.argv) < 2:
        print("Zotero Manager initialized successfully")
        print("Usage: python zotero_manager.py --help")
        sys.exit(0)

    command = sys.argv[1]

    if command in ("--help", "-h"):
        print(
            "Zotero Manager\n"
            "\nUsage:\n"
            "  python zotero_manager.py add <DOI> [tags]\n"
            "  python zotero_manager.py search <keyword>\n"
            "  python zotero_manager.py author <name>\n"
            "  python zotero_manager.py list [limit]\n"
            "  python zotero_manager.py details <DOI>\n"
            "\nExamples:\n"
            "  python zotero_manager.py search 'machine learning'\n"
            "  python zotero_manager.py author 'Smith'\n"
            "  python zotero_manager.py list 15\n"
            "  python zotero_manager.py details '10.1038/nature12373'\n"
            "  python zotero_manager.py add '10.1038/nature12373' 'neuroscience,behavior'\n"
            "\nCredentials:\n"
            "  Set ZOTERO_USER_ID and ZOTERO_API_KEY in .env file or environment variables"
        )
    elif command == "add" and len(sys.argv) > 2:
        doi = sys.argv[2]
        tags = sys.argv[3].split(',') if len(sys.argv) > 3 else None
        print(json.dumps(manager.add_by_doi(doi, tags), ensure_ascii=False, indent=2))
    elif command == "search" and len(sys.argv) > 2:
        keyword = ' '.join(sys.argv[2:])
        print(json.dumps(manager.search_by_keyword(keyword), ensure_ascii=False, indent=2))
    elif command == "author" and len(sys.argv) > 2:
        author = ' '.join(sys.argv[2:])
        print(json.dumps(manager.search_by_author(author), ensure_ascii=False, indent=2))
    elif command == "list":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        print(json.dumps(manager.list_all_items(limit), ensure_ascii=False, indent=2))
    elif command == "details" and len(sys.argv) > 2:
        doi = sys.argv[2]
        print(json.dumps(manager.get_item_details(doi), ensure_ascii=False, indent=2))
    else:
        print("Unknown command. Run with --help for usage.")
        sys.exit(1)
