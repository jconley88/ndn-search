#!/usr/bin/env python3
"""
Newburyport Newspaper Archive Searcher
A desktop application for searching and downloading historical newspaper PDFs
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Try to import tkcalendar, fall back to basic entry if not available
try:
    from tkcalendar import DateEntry
    HAS_TKCALENDAR = True
except ImportError:
    print("Warning: tkcalendar not available, using basic date inputs")
    HAS_TKCALENDAR = False
import json
import os
import requests
from bs4 import BeautifulSoup
import threading
from datetime import datetime, timedelta
import re
from urllib.parse import urljoin, urlparse
import time

class NewspaperSearcher:
    def __init__(self, root):
        self.root = root
        self.root.title("Newburyport Newspaper Archive Searcher")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # Configuration
        self.config_file = "config.json"
        self.config = self.load_config()
        
        # Variables
        self.search_term = tk.StringVar()
        self.start_date = tk.StringVar()
        self.end_date = tk.StringVar()
        self.download_dir = tk.StringVar(value=self.config.get("download_directory", os.path.expanduser("~/Downloads")))
        self.naming_pattern = tk.StringVar(value=self.config.get("naming_pattern", "{date}_{search_term}_page{page}"))
        
        # Progress tracking
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready")
        self.results_var = tk.StringVar(value="")
        
        # Base URL for the newspaper archive
        self.base_url = "https://newburyport.advantage-preservation.com"
        
        self.setup_ui()
        
    def load_config(self):
        """Load configuration from JSON file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
        return {}
    
    def save_config(self):
        """Save configuration to JSON file"""
        try:
            config = {
                "download_directory": self.download_dir.get(),
                "naming_pattern": self.naming_pattern.get(),
                "last_search_term": self.search_term.get()
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Title
        title_label = ttk.Label(main_frame, text="Newburyport Newspaper Archive Searcher", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=row, column=0, columnspan=3, pady=(0, 20))
        row += 1
        
        # Search term
        ttk.Label(main_frame, text="Search Term:").grid(row=row, column=0, sticky=tk.W, pady=5)
        search_entry = ttk.Entry(main_frame, textvariable=self.search_term, width=40)
        search_entry.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        row += 1
        
        # Date range
        ttk.Label(main_frame, text="Start Date:").grid(row=row, column=0, sticky=tk.W, pady=5)
        
        if HAS_TKCALENDAR:
            self.start_date_picker = DateEntry(main_frame, width=12, background='darkblue',
                                              foreground='white', borderwidth=2, 
                                              date_pattern='mm/dd/yyyy')
            self.start_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            
            # Set default to 100 years ago
            default_start = datetime.now() - timedelta(days=365*100)
            self.start_date_picker.set_date(default_start)
        else:
            # Fallback to regular entry field
            self.start_date_picker = ttk.Entry(main_frame, width=12)
            self.start_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            default_start = datetime.now() - timedelta(days=365*100)
            self.start_date_picker.insert(0, default_start.strftime('%m/%d/%Y'))
            
            # Add helper text
            ttk.Label(main_frame, text="(MM/DD/YYYY)", font=("Arial", 8), foreground="gray").grid(
                row=row, column=2, sticky=tk.W, padx=(5, 0))
        
        row += 1
        
        ttk.Label(main_frame, text="End Date:").grid(row=row, column=0, sticky=tk.W, pady=5)
        
        if HAS_TKCALENDAR:
            self.end_date_picker = DateEntry(main_frame, width=12, background='darkblue',
                                            foreground='white', borderwidth=2,
                                            date_pattern='mm/dd/yyyy')
            self.end_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            
            # Set default to today
            self.end_date_picker.set_date(datetime.now())
        else:
            # Fallback to regular entry field
            self.end_date_picker = ttk.Entry(main_frame, width=12)
            self.end_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            self.end_date_picker.insert(0, datetime.now().strftime('%m/%d/%Y'))
            
            # Add helper text
            ttk.Label(main_frame, text="(MM/DD/YYYY)", font=("Arial", 8), foreground="gray").grid(
                row=row, column=2, sticky=tk.W, padx=(5, 0))
        
        row += 1
        
        # Download directory
        ttk.Label(main_frame, text="Download Directory:").grid(row=row, column=0, sticky=tk.W, pady=5)
        dir_frame = ttk.Frame(main_frame)
        dir_frame.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        dir_frame.columnconfigure(0, weight=1)
        
        dir_entry = ttk.Entry(dir_frame, textvariable=self.download_dir)
        dir_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(dir_frame, text="Browse", command=self.browse_directory)
        browse_btn.grid(row=0, column=1)
        row += 1
        
        # Naming pattern
        ttk.Label(main_frame, text="File Naming:").grid(row=row, column=0, sticky=tk.W, pady=5)
        naming_entry = ttk.Entry(main_frame, textvariable=self.naming_pattern, width=40)
        naming_entry.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # Help text for naming pattern
        help_text = "Available variables: {date}, {search_term}, {page}, {title}"
        ttk.Label(main_frame, text=help_text, font=("Arial", 8), foreground="gray").grid(
            row=row+1, column=1, columnspan=2, sticky=tk.W, padx=(5, 0))
        row += 2
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=20)
        
        search_btn = ttk.Button(button_frame, text="Search & Preview", command=self.search_preview)
        search_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        download_btn = ttk.Button(button_frame, text="Download All", command=self.download_all)
        download_btn.pack(side=tk.LEFT)
        row += 1
        
        # Results display
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="5")
        results_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)
        
        # Results summary
        self.results_label = ttk.Label(results_frame, textvariable=self.results_var)
        self.results_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # Results listbox with scrollbar
        listbox_frame = ttk.Frame(results_frame)
        listbox_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        self.results_listbox = tk.Listbox(listbox_frame, height=8)
        self.results_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.results_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.results_listbox.configure(yscrollcommand=scrollbar.set)
        
        row += 1
        
        # Progress bar
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        progress_frame.columnconfigure(1, weight=1)
        
        ttk.Label(progress_frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(progress_frame, textvariable=self.status_var)
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(5, 0))
        
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                          maximum=100, length=400)
        self.progress_bar.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Set initial values
        if self.config.get("last_search_term"):
            self.search_term.set(self.config["last_search_term"])
    
    def browse_directory(self):
        """Open directory browser dialog"""
        directory = filedialog.askdirectory(initialdir=self.download_dir.get())
        if directory:
            self.download_dir.set(directory)
    
    def search_preview(self):
        """Search for results and preview them"""
        if not self.validate_inputs():
            return
        
        # Run search in background thread
        thread = threading.Thread(target=self._search_preview_worker)
        thread.daemon = True
        thread.start()
    
    def _search_preview_worker(self):
        """Worker thread for search preview"""
        try:
            self.update_status("Searching...")
            self.progress_var.set(0)
            
            # Perform search
            results = self.perform_search()
            
            # Update UI in main thread
            self.root.after(0, self._update_search_results, results)
            
        except Exception as e:
            self.root.after(0, self._show_error, f"Search failed: {str(e)}")
    
    def download_all(self):
        """Download all found results"""
        if not hasattr(self, 'search_results') or not self.search_results:
            messagebox.showwarning("No Results", "Please search for results first.")
            return
        
        if not self.validate_inputs():
            return
        
        # Run download in background thread
        thread = threading.Thread(target=self._download_worker)
        thread.daemon = True
        thread.start()
    
    def _download_worker(self):
        """Worker thread for downloading"""
        try:
            self.update_status("Downloading...")
            total_results = len(self.search_results)
            
            for i, result in enumerate(self.search_results):
                self.progress_var.set((i / total_results) * 100)
                self.update_status(f"Downloading {i+1} of {total_results}: {result['title']}")
                
                # Download PDF
                self.download_pdf(result)
                
                # Small delay to prevent overwhelming the server
                time.sleep(1)
            
            self.progress_var.set(100)
            self.update_status(f"Download complete! {total_results} files downloaded.")
            
            # Save configuration
            self.save_config()
            
        except Exception as e:
            self.root.after(0, self._show_error, f"Download failed: {str(e)}")
    
    def perform_search(self):
        """Perform the actual search on the newspaper website"""
        # Format dates for the search URL (MM/DD/YYYY to MMDDYYYY)
        if HAS_TKCALENDAR:
            start_date = self.start_date_picker.get_date().strftime("%m%d%Y")
            end_date = self.end_date_picker.get_date().strftime("%m%d%Y")
        else:
            # Parse dates from text entries
            try:
                start_date_str = self.start_date_picker.get()
                end_date_str = self.end_date_picker.get()
                
                start_date = datetime.strptime(start_date_str, '%m/%d/%Y').strftime("%m%d%Y")
                end_date = datetime.strptime(end_date_str, '%m/%d/%Y').strftime("%m%d%Y")
            except ValueError as e:
                raise Exception(f"Invalid date format. Please use MM/DD/YYYY format. Error: {e}")
        search_term = self.search_term.get().strip()
        
        # Build search URL based on actual site structure
        search_url = f"{self.base_url}/search"
        params = {
            'i': 'f',  # Search type
            'd': f"{start_date}-{end_date}",  # Date range
            'e': search_term,  # Exact phrase search term
            'm': 'between',  # Date mode
            'ord': 'e1',  # Order
            'bcn': '1'  # Additional parameter
        }
        
        # Make request with proper headers
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.get('user_agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        response = session.get(search_url, params=params)
        response.raise_for_status()
        
        # Parse results using the actual HTML structure
        soup = BeautifulSoup(response.content, 'html.parser')
        results = []
        
        # Look for result list items - based on the actual structure we saw
        result_items = soup.find_all('li')
        
        for item in result_items:
            # Find the main heading link
            heading = item.find('h2')
            if not heading:
                continue
                
            link_elem = heading.find('a')
            if not link_elem or 'href' not in link_elem.attrs:
                continue
            
            # Check if this is a viewer link (contains the newspaper content)
            if '/viewer/' not in link_elem['href']:
                continue
            
            # Extract information
            title = link_elem.get_text(strip=True)
            url = urljoin(self.base_url, link_elem['href'])
            
            # Extract date from the item - look for date paragraph
            date_elem = item.find('p')
            date_text = date_elem.get_text(strip=True) if date_elem else ""
            
            # Parse date from text like "Monday , January 21st, 1924"
            date_match = re.search(r'(\w+\s*,?\s*\w+\s+\d+\w*\s*,?\s*\d{4})', date_text)
            if date_match:
                try:
                    # Try to parse the date
                    date_str = date_match.group(1).replace(',', '').strip()
                    # Remove ordinal suffixes (st, nd, rd, th)
                    date_str = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_str)
                    
                    # Parse date variants
                    for fmt in ['%A %B %d %Y', '%B %d %Y', '%A %B %d %Y']:
                        try:
                            parsed_date = datetime.strptime(date_str, fmt)
                            formatted_date = parsed_date.strftime('%Y-%m-%d')
                            break
                        except ValueError:
                            continue
                    else:
                        formatted_date = "unknown"
                except:
                    formatted_date = "unknown"
            else:
                formatted_date = "unknown"
            
            # Extract page number from URL
            page_number = self.extract_page_number(url)
            
            # Extract newspaper title from title text
            newspaper_title = title.split(' - ')[0] if ' - ' in title else title
            
            results.append({
                'title': newspaper_title,
                'full_title': title,
                'url': url,
                'date': formatted_date,
                'page': page_number,
                'date_text': date_text
            })
        
        return results
    
    def extract_page_number(self, url):
        """Extract page number from URL"""
        page_match = re.search(r'page[_-]?(\d+)', url, re.IGNORECASE)
        return page_match.group(1) if page_match else "1"
    
    def download_pdf(self, result):
        """Download a single PDF file"""
        # Generate filename
        filename = self.generate_filename(result)
        filepath = os.path.join(self.download_dir.get(), filename)
        
        # Create directory if it doesn't exist
        os.makedirs(self.download_dir.get(), exist_ok=True)
        
        # Skip if file already exists
        if os.path.exists(filepath):
            print(f"File already exists: {filename}")
            return
        
        # First, visit the viewer page to establish session
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.get('user_agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': self.base_url
        })
        
        # Visit the viewer page first
        viewer_response = session.get(result['url'])
        viewer_response.raise_for_status()
        
        # Parse the viewer page to find the actual PDF download mechanism
        soup = BeautifulSoup(viewer_response.content, 'html.parser')
        
        # Look for download patterns - the site might have specific download URLs
        # First try: direct PDF URL construction
        url_parts = result['url'].split('/')
        if 'viewer' in url_parts:
            # Try to construct direct PDF download URL
            base_pdf_url = result['url'].replace('/viewer/', '/pdf/')
            
            # Try multiple PDF download patterns
            pdf_patterns = [
                base_pdf_url,
                base_pdf_url + '.pdf',
                result['url'].replace('viewer/?', 'pdf/?'),
                # Look for iframe or embedded PDF
            ]
            
            # Check for iframe with PDF source
            iframe = soup.find('iframe')
            if iframe and iframe.get('src'):
                iframe_src = urljoin(self.base_url, iframe['src'])
                pdf_patterns.append(iframe_src)
            
            # Try to find JavaScript download trigger
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'download' in script.string.lower():
                    # Look for PDF URLs in JavaScript
                    pdf_matches = re.findall(r'["\']([^"\']*\.pdf[^"\']*)["\']', script.string, re.IGNORECASE)
                    for match in pdf_matches:
                        pdf_patterns.append(urljoin(self.base_url, match))
            
            # Try each pattern
            for pdf_url in pdf_patterns:
                try:
                    print(f"Trying download URL: {pdf_url}")
                    
                    # Add additional headers for PDF download
                    session.headers.update({
                        'Accept': 'application/pdf,*/*',
                        'Referer': result['url']
                    })
                    
                    response = session.get(pdf_url, stream=True, timeout=30)
                    
                    # Check if response is actually a PDF
                    content_type = response.headers.get('content-type', '').lower()
                    if response.status_code == 200 and ('pdf' in content_type or 
                                                       response.content[:4] == b'%PDF'):
                        
                        # Download the PDF
                        with open(filepath, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                        
                        # Verify the file was downloaded correctly
                        if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
                            print(f"Successfully downloaded: {filename}")
                            return
                        else:
                            os.remove(filepath) if os.path.exists(filepath) else None
                            
                except Exception as e:
                    print(f"Failed to download from {pdf_url}: {e}")
                    continue
        
        # If we get here, try a fallback approach using the viewer page
        # Sometimes the PDF is embedded or requires special handling
        self._try_alternative_download(session, result, filepath)
    
    def _try_alternative_download(self, session, result, filepath):
        """Try alternative download methods when direct PDF download fails"""
        try:
            # Method 1: Look for embedded PDF in viewer page
            viewer_response = session.get(result['url'])
            soup = BeautifulSoup(viewer_response.content, 'html.parser')
            
            # Look for object or embed tags with PDF
            for tag in soup.find_all(['object', 'embed']):
                src = tag.get('src') or tag.get('data')
                if src and 'pdf' in src.lower():
                    pdf_url = urljoin(self.base_url, src)
                    response = session.get(pdf_url, stream=True)
                    if response.status_code == 200:
                        with open(filepath, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                f.write(chunk)
                        return
            
            # Method 2: Try to capture the PDF through playwright/selenium
            # This would require installing playwright, but let's provide a simpler fallback
            
            print(f"Warning: Could not download PDF for {result['title']}. Manual download may be required.")
            
        except Exception as e:
            print(f"Alternative download failed: {e}")
            raise Exception(f"Failed to download PDF: {result['title']}")
    
    def generate_filename(self, result):
        """Generate filename based on naming pattern"""
        pattern = self.naming_pattern.get()
        
        # Clean search term for filename
        clean_search = re.sub(r'[^\w\s-]', '', self.search_term.get()).strip()
        clean_search = re.sub(r'[-\s]+', '_', clean_search)
        if not clean_search:
            clean_search = "search"
        
        # Clean title
        clean_title = re.sub(r'[^\w\s-]', '', result['title']).strip()
        clean_title = re.sub(r'[-\s]+', '_', clean_title)[:50]  # Limit length
        if not clean_title:
            clean_title = "newspaper"
        
        # Format date for filename
        date_str = result['date'] if result['date'] != "unknown" else "undated"
        
        # Replace pattern variables
        filename = pattern.format(
            date=date_str,
            search_term=clean_search,
            page=result['page'],
            title=clean_title
        )
        
        # Remove any remaining invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        # Ensure .pdf extension
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        return filename
    
    def validate_inputs(self):
        """Validate user inputs"""
        if not self.search_term.get().strip():
            messagebox.showerror("Invalid Input", "Please enter a search term.")
            return False
        
        if not os.path.exists(self.download_dir.get()):
            try:
                os.makedirs(self.download_dir.get(), exist_ok=True)
            except Exception as e:
                messagebox.showerror("Invalid Directory", f"Cannot create download directory: {e}")
                return False
        
        return True
    
    def update_status(self, message):
        """Update status message"""
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def _update_search_results(self, results):
        """Update search results in UI"""
        self.search_results = results
        
        # Clear previous results
        self.results_listbox.delete(0, tk.END)
        
        # Update results display
        count = len(results)
        self.results_var.set(f"Found {count} result{'s' if count != 1 else ''}")
        
        # Populate listbox with improved formatting
        for result in results:
            # Format display text with date, title, and page
            date_display = result['date'] if result['date'] != "unknown" else "Date unknown"
            page_display = f"Page {result['page']}" if result['page'] != "1" else ""
            
            if page_display:
                display_text = f"{date_display} - {result['title']} ({page_display})"
            else:
                display_text = f"{date_display} - {result['title']}"
            
            self.results_listbox.insert(tk.END, display_text)
        
        self.update_status("Search complete")
        self.progress_var.set(0)
    
    def _show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        self.update_status("Error occurred")
        self.progress_var.set(0)

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = NewspaperSearcher(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()