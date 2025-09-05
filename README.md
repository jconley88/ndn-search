# Newburyport Newspaper Archive Searcher

A desktop GUI application for searching and downloading historical newspaper PDFs from the [Newburyport Public Library's digital archive](https://newburyport.advantage-preservation.com/). Built with Python and Tkinter.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

- **Easy Search Interface**: Simple GUI with search term and date range inputs using calendar widgets
- **Multi-page Search**: Automatically handles pagination to find results across multiple pages
- **Batch Downloads**: Find and download multiple newspaper pages at once with progress tracking
- **Smart File Naming**: Configurable naming patterns with date, search term, and page variables
- **Download Management**: Visual progress indicators and organized folder structure
- **Search History**: Dropdown with last 10 searches for quick re-use
- **Cross-Platform**: Works on macOS, Windows, and Linux

## Screenshots

*GUI interface with search fields, results preview, and download progress*

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ndn_search.git
   cd ndn_search
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python newspaper_searcher.py
   ```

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

## Building Executable

To create a standalone executable:

```bash
python build_app.py
```

This will create a packaged application in the `dist/` directory. See `build_app.py` for detailed build instructions and platform-specific notes.

## Configuration

The app automatically saves your preferences:
- **Download directory**: Where to save PDF files
- **File naming pattern**: How to name downloaded files  
- **Search history**: Last 10 searches for quick access

Settings are stored in:
- **Development**: `config.json` in project directory
- **Packaged app**: `~/.newspaper_searcher_config.json` in user's home directory

## Development

### Project Structure
```
ndn_search/
├── newspaper_searcher.py    # Main application
├── build_app.py            # Build script for creating executables
├── requirements.txt        # Python dependencies
├── tests/                  # Test scripts
├── debug/                  # Debug utilities
└── README.md              # This file
```

### Running Tests
```bash
python test_debug_search.py      # Full GUI test
python test_fixed_pagination.py  # API pagination test
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

- **Issues**: [GitHub Issues](../../issues)
- **Discussions**: [GitHub Discussions](../../discussions)
- **Source Archive**: [Newburyport Public Library](https://newburyport.advantage-preservation.com/)

## Privacy & Data

This application:
- Does not collect or transmit personal information
- Only accesses the public newspaper archive website
- Stores settings locally on your computer
- Does not require any account or registration

## License

MIT License - see [LICENSE](LICENSE) file for details.

The newspaper content accessed through this application remains the property of the respective publishers and the Newburyport Public Library.