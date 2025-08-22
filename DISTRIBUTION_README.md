# Newspaper Searcher - Distribution Package

## What You've Created

A complete, self-contained macOS desktop application for searching and downloading historical newspaper PDFs from the Newburyport Public Library's digital archive.

## Package Contents

### 📱 Ready-to-Share Application
- **`Newspaper_Searcher_v1.0.zip`** - Complete distribution package containing:
  - `Newspaper Searcher.app` - The main application
  - `install.sh` - Optional installation script
  - `README.txt` - User instructions

### 🛠 Development Files
- **`newspaper_searcher.py`** - Main application source code
- **`requirements.txt`** - Python dependencies
- **`build_app.py`** - Build script for creating the standalone app
- **`setup.py`** - Setup and installation helper

## How to Share

1. **Simple Sharing**: Send the `Newspaper_Searcher_v1.0.zip` file to others
2. **Recipients just need to**:
   - Extract the ZIP file
   - Drag `Newspaper Searcher.app` to their Applications folder
   - Launch the app (may need to right-click → Open on first launch for security)

## Application Features

### ✅ What Works
- **Search Interface**: Enter search terms and date ranges
- **Results Preview**: See what newspapers are available before downloading
- **Batch Download**: Download multiple PDFs at once
- **Configurable**: Customize download directory and file naming
- **Progress Tracking**: Visual progress bar and status updates
- **Error Handling**: User-friendly error messages

### 🔧 Technical Details
- **Size**: ~30-50MB standalone app
- **Requirements**: macOS 10.12 or later
- **Dependencies**: All bundled (no Python installation required)
- **Internet**: Required for searching and downloading newspapers

## For Recipients

### First Launch
1. Extract the ZIP file
2. Drag "Newspaper Searcher.app" to Applications folder
3. Launch from Applications (may show security warning)
4. If blocked, right-click the app and select "Open"
5. Click "Open" in the security dialog

### Usage
1. **Search Term**: Enter name or phrase to search for
2. **Date Range**: Set start and end dates (MM/DD/YYYY format)
3. **Download Directory**: Choose where to save PDF files
4. **Search**: Click "Search & Preview" to see results
5. **Download**: Click "Download All" to save newspapers

### File Naming
Default pattern: `{date}_{search_term}_page{page}.pdf`
Example: `1924-01-21_michael_cashman_page1.pdf`

## Developer Notes

### Building from Source
```bash
# Install dependencies
python setup.py install

# Run application directly
python setup.py run

# Build standalone app
python setup.py build
```

### Customization
- Modify `newspaper_searcher.py` for functionality changes
- Edit `config.json` for default settings
- Update `newspaper_searcher.spec` for packaging options

### Known Limitations
- Depends on newspaper archive website availability
- PDF download success varies by newspaper page structure
- Date picker may fall back to text input on some systems

## Troubleshooting

### Common Issues
1. **"App can't be opened"**: Right-click → Open, then click Open in security dialog
2. **No search results**: Check internet connection and date range
3. **Download fails**: Verify download directory permissions
4. **App won't start**: Check macOS version (requires 10.12+)

### Support
- Check the newspaper archive website: https://newburyport.advantage-preservation.com/
- Verify search terms and date ranges on the website directly
- Ensure adequate disk space for downloads

## Success! 🎉

You now have a complete, shareable desktop application that provides an easy-to-use interface for searching historical newspapers. The app is self-contained and doesn't require any technical setup from end users.

**Distribution file**: `Newspaper_Searcher_v1.0.zip` (ready to share!)