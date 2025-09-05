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
import sys
import requests
from bs4 import BeautifulSoup
import threading
from datetime import datetime, timedelta
import re
from urllib.parse import urljoin, urlparse
import time
import html

class NewspaperSearcher:
    def __init__(self, root):
        self.root = root
        self.root.title("Newburyport Newspaper Archive Searcher")
        self.root.geometry("600x650")
        self.root.resizable(True, True)
        
        # Configuration - use user-writable location
        if getattr(sys, 'frozen', False):
            # Running as packaged app - store config in user's home directory
            self.config_file = os.path.join(os.path.expanduser("~"), ".newspaper_searcher_config.json")
        else:
            # Running as script - store config in current directory
            self.config_file = "config.json"
        self.config = self.load_config()
        
        # Variables
        self.search_term = tk.StringVar()
        self.start_date = tk.StringVar()
        self.end_date = tk.StringVar()
        self.download_dir = tk.StringVar(value=self.config.get("download_directory", os.path.expanduser("~/Downloads")))
        self.naming_pattern = tk.StringVar(value=self.config.get("naming_pattern", "{date}_{search_term}_page{page}"))
        
        # Clear cached folder when download directory changes
        self.download_dir.trace_add('write', self._on_download_dir_change)
        # Save config when naming pattern changes
        self.naming_pattern.trace_add('write', self._on_naming_pattern_change)
        
        # Progress tracking
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready")
        self.results_var = tk.StringVar(value="")
        
        # Base URL for the newspaper archive
        self.base_url = "https://newburyport.advantage-preservation.com"
        
        # Search history management
        self.search_history = self.config.get("search_history", [])
        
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
                "user_agent": self.config.get('user_agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36'),
                "search_history": getattr(self, 'search_history', [])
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
        
        # Search term with history dropdown
        ttk.Label(main_frame, text="Search Term:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.search_combobox = ttk.Combobox(main_frame, textvariable=self.search_term, width=40, state="normal")
        self.search_combobox.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        self.search_combobox.bind('<<ComboboxSelected>>', self.on_search_history_selected)
        self.search_combobox.bind('<Return>', self.on_enter_key)
        self.update_search_history_dropdown()
        row += 1
        
        # Date range
        ttk.Label(main_frame, text="Start Date:").grid(row=row, column=0, sticky=tk.W, pady=5)
        
        if HAS_TKCALENDAR:
            self.start_date_picker = DateEntry(main_frame, width=12, background='darkblue',
                                              foreground='white', borderwidth=2, 
                                              date_pattern='mm/dd/yyyy')
            self.start_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            self.start_date_picker.bind('<Return>', self.on_enter_key)
            
            # Set default to 100 years ago
            default_start = datetime.now() - timedelta(days=365*100)
            self.start_date_picker.set_date(default_start)
        else:
            # Fallback to regular entry field
            self.start_date_picker = ttk.Entry(main_frame, width=12)
            self.start_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            self.start_date_picker.bind('<Return>', self.on_enter_key)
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
            self.end_date_picker.bind('<Return>', self.on_enter_key)
            
            # Set default to today
            self.end_date_picker.set_date(datetime.now())
        else:
            # Fallback to regular entry field
            self.end_date_picker = ttk.Entry(main_frame, width=12)
            self.end_date_picker.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(5, 0))
            self.end_date_picker.bind('<Return>', self.on_enter_key)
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
        
        # Instructions
        instructions = ttk.Label(main_frame, text="Tip: Double-click any result below to download that item individually", 
                               font=("Arial", 9), foreground="gray")
        instructions.grid(row=row, column=0, columnspan=3, pady=(0, 10))
        row += 1
        
        # Results display
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="5")
        results_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)
        
        # Results summary
        self.results_label = ttk.Label(results_frame, textvariable=self.results_var)
        self.results_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # Results listbox with scrollbars
        listbox_frame = ttk.Frame(results_frame)
        listbox_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        self.results_listbox = tk.Listbox(listbox_frame, height=10)
        self.results_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bind double-click event for individual downloads
        self.results_listbox.bind("<Double-Button-1>", self.on_item_double_click)
        
        # Vertical scrollbar
        v_scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=self.results_listbox.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.results_listbox.configure(yscrollcommand=v_scrollbar.set)
        
        # Horizontal scrollbar
        h_scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.HORIZONTAL, command=self.results_listbox.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.results_listbox.configure(xscrollcommand=h_scrollbar.set)
        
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
        
        # Set initial values from most recent search history
        self.load_most_recent_search()
    
    def browse_directory(self):
        """Open directory browser dialog"""
        directory = filedialog.askdirectory(initialdir=self.download_dir.get())
        if directory:
            self.download_dir.set(directory)
            # Clear cached search folder when download directory changes
            self._clear_cached_folder()
            # Save config when directory changes
            self.save_config()
    
    def _on_download_dir_change(self, *args):
        """Called when download directory changes"""
        self._clear_cached_folder()
        # Save config when directory changes via typing
        self.save_config()
    
    def _on_naming_pattern_change(self, *args):
        """Called when naming pattern changes"""
        # Save config when naming pattern changes
        self.save_config()
    
    def _clear_cached_folder(self):
        """Clear the cached search folder"""
        if hasattr(self, '_current_search_folder'):
            delattr(self, '_current_search_folder')
    
    def create_search_folder(self):
        """Create a unique folder for this search"""
        base_dir = self.download_dir.get()
        
        # Get date range
        if HAS_TKCALENDAR:
            start_date = self.start_date_picker.get_date().strftime("%Y%m%d")
            end_date = self.end_date_picker.get_date().strftime("%Y%m%d")
        else:
            try:
                start_date_str = self.start_date_picker.get()
                end_date_str = self.end_date_picker.get()
                start_date = datetime.strptime(start_date_str, '%m/%d/%Y').strftime("%Y%m%d")
                end_date = datetime.strptime(end_date_str, '%m/%d/%Y').strftime("%Y%m%d")
            except ValueError:
                start_date = "unknown"
                end_date = "unknown"
        
        # Clean search term (first 20 characters)
        search_term = self.search_term.get().strip()
        clean_search = re.sub(r'[^\w\s-]', '', search_term)[:20]
        clean_search = re.sub(r'[-\s]+', '_', clean_search)
        if not clean_search:
            clean_search = "search"
        
        # Create folder name: searchterm_daterange_searchdate_index
        search_date = datetime.now().strftime("%Y%m%d")
        date_range = f"{start_date}-{end_date}" if start_date != end_date else start_date
        
        # Find next available index
        index = 1
        while True:
            folder_name = f"{clean_search}_{date_range}_{search_date}_{index:03d}"
            folder_path = os.path.join(base_dir, folder_name)
            
            if not os.path.exists(folder_path):
                break
            index += 1
            
            # Safety check to prevent infinite loop
            if index > 999:
                folder_name = f"{clean_search}_{date_range}_{search_date}_{int(time.time())}"
                folder_path = os.path.join(base_dir, folder_name)
                break
        
        # Create the folder
        os.makedirs(folder_path, exist_ok=True)
        
        # Create a search info file
        info_file = os.path.join(folder_path, "search_info.txt")
        with open(info_file, 'w') as f:
            f.write(f"Search Term: {search_term}\n")
            f.write(f"Date Range: {self.start_date_picker.get() if not HAS_TKCALENDAR else self.start_date_picker.get_date().strftime('%m/%d/%Y')} - {self.end_date_picker.get() if not HAS_TKCALENDAR else self.end_date_picker.get_date().strftime('%m/%d/%Y')}\n")
            f.write(f"Search Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Results Found: {len(self.search_results)}\n")
            f.write(f"Folder: {folder_name}\n")
        
        return folder_path
    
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
            self.update_status("Preparing download...")
            
            # Create unique search folder
            search_folder = self.create_search_folder()
            total_results = len(self.search_results)
            
            self.update_status("Downloading...")
            
            for i, result in enumerate(self.search_results):
                self.progress_var.set((i / total_results) * 100)
                self.update_status(f"Downloading {i+1} of {total_results}: {result['title']}")
                
                # Update status to downloading
                self.update_result_status(i, 'downloading')
                
                try:
                    # Download PDF to the search folder
                    self.download_pdf(result, search_folder, i+1)
                    
                    # Update status to downloaded
                    self.update_result_status(i, 'downloaded')
                    
                except Exception as e:
                    print(f"Failed to download {result['title']}: {e}")
                    # Update status to failed
                    self.update_result_status(i, 'failed')
                
                # Small delay to prevent overwhelming the server
                time.sleep(1)
            
            self.progress_var.set(100)
            self.update_status(f"Download complete! {total_results} files downloaded to {search_folder}")
            
            # Save configuration
            self.save_config()
            
        except Exception as e:
            self.root.after(0, self._show_error, f"Download failed: {str(e)}")
    
    def perform_search(self):
        """Perform the actual search on the newspaper website"""
        # Format dates for the search URL (keep MM/DD/YYYY format)
        if HAS_TKCALENDAR:
            start_date = self.start_date_picker.get_date().strftime("%m/%d/%Y")
            end_date = self.end_date_picker.get_date().strftime("%m/%d/%Y")
        else:
            # Parse dates from text entries
            try:
                start_date_str = self.start_date_picker.get()
                end_date_str = self.end_date_picker.get()
                
                # Validate date format
                datetime.strptime(start_date_str, '%m/%d/%Y')
                datetime.strptime(end_date_str, '%m/%d/%Y')
                
                start_date = start_date_str
                end_date = end_date_str
            except ValueError as e:
                raise Exception(f"Invalid date format. Please use MM/DD/YYYY format. Error: {e}")
        search_term = self.search_term.get().strip()
        
        # Build base search parameters
        base_params = {
            'i': 'f',  # Search mode identifier
            'd': f"{start_date}-{end_date}",  # Date range in MM/DD/YYYY-MM/DD/YYYY format
            'e': search_term,  # Exact phrase search term
            'm': 'between',  # Date mode
            'ord': 'e1',  # Order parameter
            'bcn': '1'  # Collection parameter
        }
        
        # Set up session with proper headers
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.get('user_agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://newburyport.advantage-preservation.com/advancesearch',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Start with page 1 to get initial results and pagination info
        all_results = []
        page = 1
        max_pages = 50  # Safety limit to prevent infinite loops
        search_url = f"{self.base_url}/search"
        
        # First, get the initial search page to extract pagination parameters
        initial_response = session.get(search_url, params=base_params)
        initial_response.raise_for_status()
        initial_soup = BeautifulSoup(initial_response.content, 'html.parser')
        
        # Extract pagination parameters from the initial page
        pagination_info = self.extract_pagination_info(initial_soup)
        if not pagination_info:
            # Fall back to single page search
            print("❌ Could not extract pagination info, falling back to single page")
            page_results, _ = self.parse_search_results(initial_response.content)
            return page_results
        
        total_results = pagination_info.get('total_results', 0)
        total_pages = pagination_info.get('total_pages', 1)
        qstr = pagination_info.get('qstr', '')
        rurl = pagination_info.get('rurl', '')
        
        print(f"✅ Detected {total_results} total results across {total_pages} pages")
        max_pages = min(total_pages, max_pages)  # Use detected page count
        
        # Now use the correct AJAX endpoint for pagination
        ajax_url = f"{self.base_url}/SearchResults/SearchAsync"
        
        while page <= max_pages:
            try:
                self.update_status(f"Searching page {page} of {max_pages}...")
                
                if page == 1:
                    # For first page, use results we already have
                    page_results, _ = self.parse_search_results(initial_response.content)
                else:
                    # For subsequent pages, use AJAX endpoint
                    timestamp = int(time.time() * 1000)  # Current timestamp in milliseconds
                    
                    ajax_params = {
                        'Qstr': qstr,
                        'RUrl': rurl,
                        'Currentpagenumber': page,
                        'resultCount': total_results,
                        '_': timestamp
                    }
                    
                    response = session.get(ajax_url, params=ajax_params)
                    response.raise_for_status()
                    
                    # Parse AJAX response - it's JSON containing HTML string
                    try:
                        json_response = response.json()
                        
                        # The JSON response is a string containing HTML
                        if isinstance(json_response, str):
                            html_content = json_response
                        else:
                            # If it's a dict, look for common keys
                            html_content = json_response.get('html', '') or json_response.get('content', '') or str(json_response)
                        
                        # Parse the HTML content from JSON
                        page_results, _ = self.parse_search_results(html_content.encode('utf-8'))
                        
                    except (json.JSONDecodeError, TypeError) as e:
                        print(f"   ❌ Failed to parse JSON response: {e}")
                        # Fall back to treating as HTML
                        page_results, _ = self.parse_search_results(response.content)
                
                if not page_results:
                    print(f"No results found on page {page}, stopping")
                    break
                
                # Remove duplicates by URL before adding to results
                new_results = []
                existing_urls = set(result['url'] for result in all_results)
                
                for result in page_results:
                    if result['url'] not in existing_urls:
                        new_results.append(result)
                        existing_urls.add(result['url'])
                
                all_results.extend(new_results)
                print(f"Page {page}: Found {len(page_results)} results, {len(new_results)} new unique results")
                
                page += 1
                
                # Small delay to be respectful to the server
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error retrieving page {page}: {e}")
                # If we're on page 1, re-raise the error
                if page == 1:
                    raise
                # For subsequent pages, just stop pagination
                break
        
        self.update_status(f"Found {len(all_results)} total results across {page-1} pages")
        return all_results
    
    def extract_pagination_info(self, soup):
        """Extract pagination parameters from the initial search page"""
        try:
            # Look for hidden form fields that contain pagination info
            total_results_elem = soup.find('input', {'name': 'BrowseResultCount'})
            total_pages_elem = soup.find('input', {'name': 'BrowseTotalPageNumber'})
            
            # Get the total results and pages
            total_results = 0
            total_pages = 1
            
            if total_results_elem and total_results_elem.get('value'):
                try:
                    total_results = int(total_results_elem.get('value'))
                except ValueError:
                    pass
            
            if total_pages_elem and total_pages_elem.get('value'):
                try:
                    total_pages = int(total_pages_elem.get('value'))
                except ValueError:
                    pass
            
            # If we didn't find the hidden fields, return None to fall back to single page
            if total_results == 0:
                return None
            
            # Extract current search URL to build Qstr and RUrl
            current_url = soup.find('input', {'name': 'searchModels.Url'})
            state_elem = soup.find('input', {'name': 'Location.StateId'})
            
            if current_url and current_url.get('value'):
                full_url = current_url.get('value')
                
                # Extract query string from URL
                from urllib.parse import urlparse, parse_qs
                parsed = urlparse(full_url)
                query_params = parse_qs(parsed.query)
                
                state_id = "2071"  # Default for Massachusetts
                if state_elem and state_elem.get('value'):
                    state_id = state_elem.get('value')
                
                # Build parameters to match the working test script format
                search_term = query_params.get('e', [''])[0]
                date_range = query_params.get('d', [''])[0]
                
                # Build Qstr exactly like the working test script
                qstr = f"st={state_id}&i=f&d={date_range.replace('/', '%2f')}&bcn=1&e={search_term.replace(' ', '+')}&m=between&ord=e1"
                
                # Build RUrl exactly like the working test script  
                rurl = f"/search?st={state_id}&i=f&d={date_range}&bcn=1&e={search_term.replace(' ', '%20')}&m=between&ord=e1"
                
                return {
                    'total_results': total_results,
                    'total_pages': total_pages,
                    'qstr': qstr,
                    'rurl': rurl
                }
            
            return None
            
        except Exception as e:
            print(f"   ❌ Error extracting pagination info: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def detect_total_pages(self, soup):
        """Detect total number of pages from pagination controls"""
        try:
            # Look for pagination controls - numbered page links
            page_links = soup.find_all('a', href=True)
            max_page = 1
            
            for link in page_links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                # Check if this looks like a page number link
                if text.isdigit():
                    try:
                        page_num = int(text)
                        max_page = max(max_page, page_num)
                    except ValueError:
                        continue
                
                # Also check href for page parameters
                if 'page=' in href or 'p=' in href:
                    page_match = re.search(r'(?:page|p)=(\d+)', href)
                    if page_match:
                        try:
                            page_num = int(page_match.group(1))
                            max_page = max(max_page, page_num)
                        except ValueError:
                            continue
            
            # Look for "of X pages" or similar text
            page_info_text = soup.get_text()
            page_info_match = re.search(r'(?:page\s+\d+\s+of\s+(\d+)|(\d+)\s+pages?)', page_info_text, re.IGNORECASE)
            if page_info_match:
                try:
                    total_from_text = int(page_info_match.group(1) or page_info_match.group(2))
                    max_page = max(max_page, total_from_text)
                except (ValueError, TypeError):
                    pass
            
            return max_page if max_page > 1 else None
            
        except Exception as e:
            print(f"Error detecting total pages: {e}")
            return None
    
    def parse_search_results(self, html_content):
        """Parse search results from HTML content, returning (results, total_pages)"""
        soup = BeautifulSoup(html_content, 'html.parser')
        results = []
        
        # Check for results in the hidden input field (website uses JavaScript to load results)
        hidden_results = soup.find('input', {'id': 'hdnbindresultSERPdatastr'})
        if hidden_results and hidden_results.get('value'):
            # Parse the HTML content from the hidden field
            results_html = hidden_results['value']
            # Decode HTML entities
            results_html = html.unescape(results_html)
            
            # Parse the results HTML
            results_soup = BeautifulSoup(results_html, 'html.parser')
            result_panels = results_soup.find_all('div', class_='searchResultPanel')
        else:
            # Fallback: Look for search result panels directly in the page
            result_panels = soup.find_all('div', class_='searchResultPanel')
        
        # Try to detect total pages from pagination info
        total_pages = self.detect_total_pages(soup)
        
        for panel in result_panels:
            try:
                # Find the main heading link - look for h3 or h2 with link
                title_elem = panel.find(['h3', 'h2'])
                if not title_elem:
                    continue
                    
                link_elem = title_elem.find('a')
                if not link_elem or 'href' not in link_elem.attrs:
                    continue
                
                # Extract information
                title = link_elem.get_text(strip=True)
                url = urljoin(self.base_url, link_elem['href'])
                
                # Look for date information in the panel
                date_text = ""
                date_elem = panel.find('div', class_='date') or panel.find('span', class_='date')
                if date_elem:
                    date_text = date_elem.get_text(strip=True)
                else:
                    # Look for date in any text content
                    all_text = panel.get_text()
                    date_match = re.search(r'(\w+\s*,?\s*\w+\s+\d+\w*\s*,?\s*\d{4})', all_text)
                    if date_match:
                        date_text = date_match.group(1)
                
                # Parse date
                formatted_date = self.parse_date_text(date_text)
                
                
                # Extract page number from URL or content
                page_number = self.extract_page_number(url)
                
                # Look for page information in the panel text
                page_match = re.search(r'page\s*(\d+)', panel.get_text(), re.IGNORECASE)
                if page_match:
                    page_number = page_match.group(1)
                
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
                
            except Exception as e:
                print(f"Error parsing result panel: {e}")
                continue
        
        # If no search result panels found, try the original method with list items
        if not results:
            result_items = soup.find_all('li')
            
            for item in result_items:
                try:
                    # Find the main heading link
                    heading = item.find(['h2', 'h3', 'h4'])
                    if not heading:
                        continue
                        
                    link_elem = heading.find('a')
                    if not link_elem or 'href' not in link_elem.attrs:
                        continue
                    
                    # Check if this looks like a newspaper result
                    href = link_elem['href']
                    if not any(keyword in href.lower() for keyword in ['viewer', 'page', 'newspaper', 'article']):
                        continue
                    
                    # Extract information
                    title = link_elem.get_text(strip=True)
                    url = urljoin(self.base_url, href)
                    
                    # Extract date from the item
                    date_text = ""
                    date_elem = item.find('p') or item.find('div')
                    if date_elem:
                        date_text = date_elem.get_text(strip=True)
                    
                    formatted_date = self.parse_date_text(date_text)
                    page_number = self.extract_page_number(url)
                    newspaper_title = title.split(' - ')[0] if ' - ' in title else title
                    
                    results.append({
                        'title': newspaper_title,
                        'full_title': title,
                        'url': url,
                        'date': formatted_date,
                        'page': page_number,
                        'date_text': date_text
                    })
                    
                except Exception as e:
                    print(f"Error parsing list item: {e}")
                    continue
        
        return results, total_pages
    
    def parse_date_text(self, date_text):
        """Parse date text into standard format"""
        if not date_text:
            return "unknown"
        
        # Clean up the date text - remove newspaper name prefixes like "Herald"
        cleaned_text = re.sub(r'^[A-Za-z]+', '', date_text)
        
        # Look for date patterns in the cleaned text
        date_match = re.search(r'(\w+\s*,?\s*\w+\s+\d+\w*\s*,?\s*\d{4})', cleaned_text)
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
                        return parsed_date.strftime('%Y-%m-%d')
                    except ValueError:
                        continue
            except:
                pass
        
        # Try to find just year if full date parsing fails
        year_match = re.search(r'\b(19\d{2}|20\d{2})\b', date_text)
        if year_match:
            return f"{year_match.group(1)}-01-01"
            
        return "unknown"
    
    def extract_page_number(self, url):
        """Extract page number from URL"""
        # First try to find page in the filename pattern: english_1, english_3, etc.
        filename_page_match = re.search(r'english_(\d+)', url, re.IGNORECASE)
        if filename_page_match:
            return filename_page_match.group(1)
        
        # Fallback to looking for general page patterns
        page_match = re.search(r'page[_-]?(\d+)', url, re.IGNORECASE)
        return page_match.group(1) if page_match else "1"
    
    def download_pdf(self, result, search_folder, index):
        """Download a single PDF file to the search folder"""
        # Generate filename with index for uniqueness
        filename = self.generate_filename(result, index)
        filepath = os.path.join(search_folder, filename)
        
        # If file exists, find next available index
        if os.path.exists(filepath):
            name_parts = filename.rsplit('.', 1)
            base_name = name_parts[0]
            extension = name_parts[1]
            
            # Find next available index
            duplicate_index = 1
            while True:
                filename = f"{base_name}_{duplicate_index}.{extension}"
                filepath = os.path.join(search_folder, filename)
                if not os.path.exists(filepath):
                    break
                duplicate_index += 1
        
        print(f"Downloading to: {filepath}")
        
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
            
            # Check for iframe with PDF source - this is the correct method
            iframe = soup.find('iframe')
            if iframe and iframe.get('src'):
                iframe_src = iframe['src']
                print(f"Found iframe src: {iframe_src}")
                
                # Extract PDF ID from iframe src
                # Pattern: /viewer/GetPdfFile?{PDF_ID}
                pdf_match = re.search(r'/viewer/GetPdfFile\?(\d+)', iframe_src)
                if pdf_match:
                    pdf_id = pdf_match.group(1)
                    pdf_url = f"{self.base_url}/viewer/GetPdfFile?{pdf_id}"
                    print(f"Extracted PDF URL: {pdf_url}")
                    
                    # Try to download the PDF directly
                    session.headers.update({
                        'Accept': 'application/pdf,*/*',
                        'Referer': result['url']
                    })
                    
                    try:
                        response = session.get(pdf_url, stream=True, timeout=30)
                        
                        if response.status_code == 200:
                            # Verify it's actually a PDF
                            content_type = response.headers.get('content-type', '').lower()
                            if 'pdf' in content_type or response.content[:4] == b'%PDF':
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
                        print(f"Failed to download PDF directly: {e}")
                
                # Fallback: try the iframe URL itself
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
    
    def generate_filename(self, result, index):
        """Generate filename with index for uniqueness"""
        # Format date for filename
        date_str = result['date'] if result['date'] != "unknown" else "undated"
        
        # Page number from the newspaper
        page_num = result['page'] if result['page'] else "1"
        
        # Create filename: {date} {id} pg {page_num} NDN.pdf
        filename = f"{date_str} {index:03d} pg {page_num} NDN.pdf"
        
        # Remove any remaining invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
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
        
        # Initialize download status for each result
        for i, result in enumerate(self.search_results):
            result['download_status'] = 'pending'  # pending, downloading, downloaded, failed
        
        # Add to search history (even if no results)
        # Get the date range used for this search
        if HAS_TKCALENDAR:
            start_date = self.start_date_picker.get_date().strftime("%m/%d/%Y")
            end_date = self.end_date_picker.get_date().strftime("%m/%d/%Y")
        else:
            start_date = self.start_date_picker.get()
            end_date = self.end_date_picker.get()
        
        search_term = self.search_term.get().strip()
        if search_term:
            self.add_to_search_history(search_term, start_date, end_date)
            # Save config after successful search to persist search history
            self.save_config()
        
        # Clear previous results
        self.results_listbox.delete(0, tk.END)
        
        # Update results display
        count = len(results)
        self.results_var.set(f"Found {count} result{'s' if count != 1 else ''}")
        
        # Populate listbox with improved formatting
        self.refresh_results_display()
        
        self.update_status("Search complete")
        self.progress_var.set(0)
    
    def refresh_results_display(self):
        """Refresh the results listbox with current status indicators"""
        if not hasattr(self, 'search_results'):
            return
            
        # Clear current display
        self.results_listbox.delete(0, tk.END)
        
        # Repopulate with status indicators
        for i, result in enumerate(self.search_results):
            # Format display text with date, title, and page
            date_display = result['date'] if result['date'] != "unknown" else "Date unknown"
            page_display = f"Page {result['page']}"
            base_text = f"{date_display} - {result['title']} ({page_display})"
            
            # Add status icon prefix
            status = result.get('download_status', 'pending')
            if status == 'downloading':
                status_icon = "🔄"  # Larger spinning arrows icon
            elif status == 'downloaded':
                status_icon = "✅"  # Green checkmark with background
            elif status == 'failed':
                status_icon = "❌"  # Red X with background
            else:  # pending
                status_icon = "⚪"  # White circle
            
            display_text = f"{status_icon} {base_text}"
            
            self.results_listbox.insert(tk.END, display_text)
            
            # Keep text black - let the colored icons indicate status
            # (Tkinter Listbox doesn't support partial text coloring)
    
    def update_result_status(self, result_index, status):
        """Update the download status of a specific result"""
        if hasattr(self, 'search_results') and 0 <= result_index < len(self.search_results):
            self.search_results[result_index]['download_status'] = status
            # Refresh the display to show the updated status
            self.root.after(0, self.refresh_results_display)
    
    def _show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        self.update_status("Error occurred")
        self.progress_var.set(0)
    
    def on_item_double_click(self, event):
        """Handle double-click on a result item to download individual PDF"""
        selection = self.results_listbox.curselection()
        if not selection:
            return
        
        # Check if we have search results
        if not hasattr(self, 'search_results') or not self.search_results:
            messagebox.showwarning("No Results", "Please search for results first.")
            return
        
        # Get the selected result
        index = selection[0]
        if index >= len(self.search_results):
            return
        
        selected_result = self.search_results[index]
        
        # Run download in background thread
        thread = threading.Thread(target=self._download_single_item, args=(selected_result, index + 1))
        thread.daemon = True
        thread.start()
    
    def _download_single_item(self, result, item_index):
        """Download a single item in background thread"""
        try:
            # Find the result index in the search results
            result_index = -1
            for i, search_result in enumerate(self.search_results):
                if (search_result['url'] == result['url'] and 
                    search_result['date'] == result['date'] and 
                    search_result['page'] == result['page']):
                    result_index = i
                    break
            
            # Update status to downloading
            if result_index >= 0:
                self.update_result_status(result_index, 'downloading')
            
            self.update_status(f"Downloading: {result['title']}")
            self.progress_var.set(0)
            
            # Create or find the search folder (reuse existing if available)
            search_folder = self.get_or_create_search_folder()
            
            # Download the PDF
            self.download_pdf(result, search_folder, item_index)
            
            # Update status to downloaded
            if result_index >= 0:
                self.update_result_status(result_index, 'downloaded')
            
            self.progress_var.set(100)
            self.update_status(f"Downloaded: {result['title']}")
            
            # Reset status after a few seconds
            self.root.after(3000, lambda: self.update_status("Ready"))
            self.root.after(3000, lambda: self.progress_var.set(0))
            
        except Exception as e:
            # Update status to failed
            if 'result_index' in locals() and result_index >= 0:
                self.update_result_status(result_index, 'failed')
            self.root.after(0, self._show_error, f"Download failed: {str(e)}")
    
    def get_or_create_search_folder(self):
        """Get existing search folder or create a new one"""
        # Check if we already have a folder from a previous download
        if hasattr(self, '_current_search_folder') and os.path.exists(self._current_search_folder):
            return self._current_search_folder
        
        # Create new search folder
        self._current_search_folder = self.create_search_folder()
        
        # Ensure the folder exists
        os.makedirs(self._current_search_folder, exist_ok=True)
        
        return self._current_search_folder
    
    def add_to_search_history(self, search_term, start_date, end_date):
        """Add a search to the history"""
        # Create search entry
        search_entry = {
            "term": search_term,
            "start_date": start_date,
            "end_date": end_date,
            "timestamp": time.time()
        }
        
        # Remove duplicates (same term and date range)
        self.search_history = [h for h in self.search_history 
                              if not (h["term"] == search_term and 
                                     h["start_date"] == start_date and 
                                     h["end_date"] == end_date)]
        
        # Add to beginning of list
        self.search_history.insert(0, search_entry)
        
        # Keep only last 10 searches
        self.search_history = self.search_history[:10]
        
        # Update dropdown
        self.update_search_history_dropdown()
    
    def update_search_history_dropdown(self):
        """Update the search history dropdown values"""
        if not hasattr(self, 'search_combobox'):
            return
            
        # Create display values
        dropdown_values = []
        for entry in self.search_history:
            display_text = f"{entry['term']} ({entry['start_date']} - {entry['end_date']})"
            dropdown_values.append(display_text)
        
        # Update combobox values
        self.search_combobox['values'] = dropdown_values
    
    def on_search_history_selected(self, event):
        """Handle selection from search history dropdown"""
        selection = self.search_combobox.get()
        if not selection or not self.search_history:
            return
        
        # Find the selected history entry
        for entry in self.search_history:
            expected_display = f"{entry['term']} ({entry['start_date']} - {entry['end_date']})"
            if selection == expected_display:
                # Update search term
                self.search_term.set(entry['term'])
                
                # Update date fields
                if HAS_TKCALENDAR:
                    try:
                        start_date = datetime.strptime(entry['start_date'], '%m/%d/%Y').date()
                        end_date = datetime.strptime(entry['end_date'], '%m/%d/%Y').date()
                        self.start_date_picker.set_date(start_date)
                        self.end_date_picker.set_date(end_date)
                    except ValueError:
                        pass
                else:
                    self.start_date_picker.delete(0, tk.END)
                    self.start_date_picker.insert(0, entry['start_date'])
                    self.end_date_picker.delete(0, tk.END)
                    self.end_date_picker.insert(0, entry['end_date'])
                break
    
    def on_enter_key(self, event):
        """Handle Enter key press to trigger search"""
        self.search_preview()
    
    def load_most_recent_search(self):
        """Load the most recent search from history as default values"""
        if self.search_history:
            # Get the most recent search (first in list)
            recent_search = self.search_history[0]
            
            # Set search term
            self.search_term.set(recent_search['term'])
            
            # Set date fields
            if HAS_TKCALENDAR:
                try:
                    start_date = datetime.strptime(recent_search['start_date'], '%m/%d/%Y').date()
                    end_date = datetime.strptime(recent_search['end_date'], '%m/%d/%Y').date()
                    self.start_date_picker.set_date(start_date)
                    self.end_date_picker.set_date(end_date)
                except ValueError:
                    # Fall back to default dates if parsing fails
                    self.set_default_dates()
            else:
                self.start_date_picker.delete(0, tk.END)
                self.start_date_picker.insert(0, recent_search['start_date'])
                self.end_date_picker.delete(0, tk.END)
                self.end_date_picker.insert(0, recent_search['end_date'])
        else:
            # No search history, use default dates
            self.set_default_dates()
    
    def set_default_dates(self):
        """Set default date range (100 years ago to today)"""
        if HAS_TKCALENDAR:
            import datetime as dt
            default_start = dt.datetime.now() - dt.timedelta(days=365*100)
            self.start_date_picker.set_date(default_start.date())
            self.end_date_picker.set_date(dt.datetime.now().date())
        else:
            from datetime import timedelta
            default_start = datetime.now() - timedelta(days=365*100)
            self.start_date_picker.delete(0, tk.END)
            self.start_date_picker.insert(0, default_start.strftime('%m/%d/%Y'))
            self.end_date_picker.delete(0, tk.END)
            self.end_date_picker.insert(0, datetime.now().strftime('%m/%d/%Y'))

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