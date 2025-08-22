# Newburyport Newspaper Archive Searcher

A desktop application for searching and downloading historical newspaper PDFs from the Newburyport Public Library's digital archive.

## Features

- **Easy Search Interface**: Simple GUI with search term and date range inputs
- **Batch Downloads**: Find and download multiple newspaper pages at once
- **Configurable Settings**: Customize download directory and file naming patterns
- **Progress Tracking**: Visual progress bar and status updates
- **Self-Contained**: No installation required - just run the app

## System Requirements

- macOS 10.12 or later
- Internet connection for downloading newspapers

## Quick Start

1. **Download** the application ZIP file
2. **Extract** the ZIP file
3. **Drag** the `Newspaper Searcher.app` to your Applications folder
4. **Launch** the app from Applications or Launchpad

## How to Use

1. **Enter Search Term**: Type the name or phrase you want to search for
2. **Set Date Range**: Choose start and end dates for your search
3. **Choose Download Location**: Select where to save the PDF files
4. **Search & Preview**: Click "Search & Preview" to see available results
5. **Download**: Click "Download All" to save all found newspapers

## File Naming

You can customize how downloaded files are named using these variables:

- `{date}` - Publication date (YYYY-MM-DD format)
- `{search_term}` - Your search term
- `{page}` - Page number
- `{title}` - Newspaper title

**Default pattern**: `{date}_{search_term}_page{page}`
**Example filename**: `1924-01-21_michael_cashman_page1.pdf`

## Configuration

The app saves your preferences automatically:
- Last used download directory
- File naming pattern
- Previous search terms

Settings are stored in a `config.json` file next to the application.

## Troubleshooting

### "App can't be opened" error
1. Right-click the app and select "Open"
2. Click "Open" in the security dialog
3. The app will remember this choice for future runs

### No search results found
- Check your internet connection
- Verify the search term spelling
- Try a broader date range
- The newspaper archive may be temporarily unavailable

### Download fails
- Ensure you have write permissions to the download directory
- Check available disk space
- Try a different download directory

## Building from Source

If you want to modify or build the application yourself:

1. **Install Python 3.8+**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application**:
   ```bash
   python newspaper_searcher.py
   ```
4. **Build standalone app**:
   ```bash
   pyinstaller --onedir --windowed --name "Newspaper Searcher" newspaper_searcher.py
   ```

## Support

For issues or questions, please check:
- This README file for common solutions
- The newspaper archive website: https://newburyport.advantage-preservation.com/

## Privacy

This application:
- Does not collect or transmit personal information
- Only accesses the public newspaper archive website
- Stores settings locally on your computer
- Does not require any account or registration

## License

This software is provided as-is for personal use. The newspaper content accessed through this application remains the property of the respective publishers and the Newburyport Public Library.