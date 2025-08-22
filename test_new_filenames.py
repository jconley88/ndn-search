#!/usr/bin/env python3
"""
Test the new filename generation with folders and indexes
"""

import os
import re
from datetime import datetime

def generate_filename(result, index):
    """Generate filename with index for uniqueness"""
    # Use index as primary identifier and add descriptive information
    
    # Format date for filename
    date_str = result['date'] if result['date'] != "unknown" else "undated"
    
    # Clean title for readability
    clean_title = re.sub(r'[^\w\s-]', '', result['title']).strip()
    clean_title = re.sub(r'[-\s]+', '_', clean_title)[:30]  # Limit length
    if not clean_title:
        clean_title = "newspaper"
    
    # Page number from the newspaper
    page_info = f"page{result['page']}" if result['page'] != "1" else "page1"
    
    # Create filename: index_date_title_page.pdf
    filename = f"{index:03d}_{date_str}_{clean_title}_{page_info}.pdf"
    
    # Remove any remaining invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    return filename

def create_search_folder_example(search_term, start_date, end_date, base_dir):
    """Example of search folder creation"""
    
    # Clean search term (first 20 characters)
    clean_search = re.sub(r'[^\w\s-]', '', search_term)[:20]
    clean_search = re.sub(r'[-\s]+', '_', clean_search)
    if not clean_search:
        clean_search = "search"
    
    # Create folder name: searchterm_daterange_searchdate_index
    search_date = datetime.now().strftime("%Y%m%d")
    start_formatted = datetime.strptime(start_date, '%m/%d/%Y').strftime("%Y%m%d")
    end_formatted = datetime.strptime(end_date, '%m/%d/%Y').strftime("%Y%m%d")
    date_range = f"{start_formatted}-{end_formatted}" if start_formatted != end_formatted else start_formatted
    
    # Find next available index
    index = 1
    while True:
        folder_name = f"{clean_search}_{date_range}_{search_date}_{index:03d}"
        folder_path = os.path.join(base_dir, folder_name)
        
        if not os.path.exists(folder_path):
            break
        index += 1
        
        # Safety check
        if index > 999:
            folder_name = f"{clean_search}_{date_range}_{search_date}_{int(time.time())}"
            folder_path = os.path.join(base_dir, folder_name)
            break
    
    return folder_path, folder_name

# Sample results
sample_results = [
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date': '1924-01-21',
        'page': '1'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date': '1924-01-03',
        'page': '3'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date': '1924-01-07',
        'page': '1'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date': '1924-01-08',
        'page': '1'
    }
]

print("Testing new folder and filename system:")
print("=" * 60)

# Test folder creation
search_term = "michael cashman"
start_date = "01/01/1924"
end_date = "01/31/1924"
base_dir = "/tmp"  # Just for testing

folder_path, folder_name = create_search_folder_example(search_term, start_date, end_date, base_dir)

print(f"Search term: {search_term}")
print(f"Date range: {start_date} - {end_date}")
print(f"Generated folder: {folder_name}")
print(f"Full path: {folder_path}")
print()

print("Generated filenames:")
for i, result in enumerate(sample_results, 1):
    filename = generate_filename(result, i)
    print(f"  {i}. {filename}")

print()
print("Benefits of this system:")
print("- Each search gets its own folder")
print("- Folder names include search term, date range, and search date")
print("- Multiple searches on same day get different index numbers")
print("- Filenames within folder use sequential indexes (001, 002, etc.)")
print("- No filename conflicts possible")
print("- Easy to organize and find searches")