# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a desktop GUI application for searching and downloading historical newspaper PDFs from the Newburyport Public Library's digital archive. The application is built with Python/Tkinter and packaged as a standalone macOS app using PyInstaller.

## Architecture

**Core Components:**
- `newspaper_searcher.py` - Main application with single `NewspaperSearcher` class containing all functionality
- GUI built with Tkinter, using tkcalendar for date inputs (with fallback to basic entry)
- Web scraping uses requests + BeautifulSoup for search and PDF downloads
- Configuration stored in JSON format in user's home directory when packaged

**Key Technical Details:**
- **Multi-page search**: Uses AJAX pagination with JSON responses to collect results across multiple pages
- **PDF Downloads**: Direct HTTP downloads with unique filename generation to prevent overwrites
- **Search folders**: Creates timestamped subdirectories for each search to organize downloads
- **Download tracking**: Visual indicators in results list show download status (pending/downloading/completed/failed)
- **Search history**: Dropdown with last 10 searches, persisted in config

## Common Development Commands

**Run the application:**
```bash
source venv_homebrew/bin/activate && python newspaper_searcher.py
```

**Install dependencies:**
```bash
source venv_homebrew/bin/activate 
pip install -r requirements.txt
```

**Package for distribution:**
```bash
source venv_homebrew/bin/activate 
rm -rf dist build # must be done before building or it will fail
python build_app.py  # Recommended - uses proper spec file
# OR manually:
pyinstaller --windowed --onedir --icon=icon.ico --add-data "icon.png:." --name "Newspaper Searcher" newspaper_searcher.py -y
```

**Clean build artifacts:**
```bash
rm -rf dist build
```

**Test search functionality:**
```bash
python test_debug_search.py  # Full GUI test with known working search
python test_fixed_pagination.py  # Direct API test for pagination
```

## Configuration System

- **Development**: `config.json` in project directory
- **Packaged app**: `~/.newspaper_searcher_config.json` in user's home directory
- Contains download directory, naming pattern, search history, and user agent
- Auto-saves on changes to prevent data loss

## Search Implementation Details

**Target Website**: `https://newburyport.advantage-preservation.com`

**Search Flow:**
1. POST to `/advancesearch` with form data
2. Parse initial results page for pagination info
3. Use AJAX calls to `/SearchResults/SearchAsync` for additional pages
4. Parse JSON responses containing HTML fragments
5. Extract search result metadata and PDF URLs

**Pagination Parameters:**
- `Qstr`: Encoded search parameters 
- `RUrl`: Return URL with search context
- `Currentpagenumber`: Page number to fetch
- `resultCount`: Total results across all pages

## File Naming System

Uses configurable pattern with variables:
- `{date}` - Publication date (YYYY-MM-DD)
- `{search_term}` - Search term used
- `{page}` - Page number 
- `{title}` - Newspaper title

Default: `{date}_{search_term}_page{page}`

## Test Files

- `test_debug_search.py` - Complete GUI test with known working search parameters
- `test_fixed_pagination.py` - Direct API test for multi-page search functionality
- Other `test_*.py` files are debugging scripts for specific features

## Known Issues

- Tkinter installation warnings during PyInstaller packaging (can be ignored)
- macOS Gatekeeper requires manual approval for first run
- PDF downloads may fail if newspaper archive website changes structure