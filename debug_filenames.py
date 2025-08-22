#!/usr/bin/env python3
"""
Debug filename generation to see why all PDFs get the same name
"""

import re
from datetime import datetime

def parse_date_text(date_text):
    """Parse date text into standard format"""
    if not date_text:
        return "unknown"
        
    # Look for date patterns in the text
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

def extract_page_number(url):
    """Extract page number from URL"""
    page_match = re.search(r'page[_-]?(\d+)', url, re.IGNORECASE)
    return page_match.group(1) if page_match else "1"

def generate_filename(result, search_term, pattern):
    """Generate filename based on naming pattern"""
    
    # Clean search term for filename
    clean_search = re.sub(r'[^\w\s-]', '', search_term).strip()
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
    
    # Extract a unique identifier from the URL to prevent filename conflicts
    unique_id = ""
    fn_match = re.search(r'fn=([^&]+)', result['url'])
    if fn_match:
        # Extract just the date and page part for uniqueness
        import urllib.parse
        fn_part = urllib.parse.unquote(fn_match.group(1))
        unique_match = re.search(r'(\d{8}_english_\d+)', fn_part)
        if unique_match:
            unique_id = f"_{unique_match.group(1)}"
    
    # Replace pattern variables
    filename = pattern.format(
        date=date_str,
        search_term=clean_search,
        page=result['page'],
        title=clean_title
    )
    
    # Add unique identifier before the extension to prevent conflicts
    if unique_id:
        filename = filename.replace('.pdf', f'{unique_id}.pdf')
    
    # Remove any remaining invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Ensure .pdf extension
    if not filename.endswith('.pdf'):
        filename += '.pdf'
    
    return filename

# Sample results from our search - these are the actual results we found
sample_results = [
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date_text': 'Monday , January 21st, 1924',
        'url': 'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240121_english_1&df=1&dt=8&cid=2710'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date_text': 'Thursday , January 3rd, 1924',
        'url': 'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240103_english_3&df=1&dt=8&cid=2710'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date_text': 'Monday , January 7th, 1924',
        'url': 'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240107_english_1&df=1&dt=8&cid=2710'
    },
    {
        'title': 'Newburyport Daily News and Newburyport Herald',
        'date_text': 'Tuesday , January 8th, 1924',
        'url': 'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240108_english_1&df=1&dt=8&cid=2710'
    }
]

print("Testing filename generation for sample results:")
print("=" * 60)

search_term = "michael cashman"
pattern = "{date}_{search_term}_page{page}"

for i, result in enumerate(sample_results):
    # Parse the date
    parsed_date = parse_date_text(result['date_text'])
    
    # Extract page from URL
    page_number = extract_page_number(result['url'])
    
    # Create full result object
    full_result = {
        'title': result['title'],
        'date': parsed_date,
        'page': page_number,
        'date_text': result['date_text'],
        'url': result['url']
    }
    
    # Debug unique ID extraction
    import urllib.parse
    fn_match = re.search(r'fn=([^&]+)', result['url'])
    unique_debug = "No fn parameter"
    if fn_match:
        fn_part = urllib.parse.unquote(fn_match.group(1))
        unique_debug = f"fn_part: {fn_part}"
        unique_match = re.search(r'(\d{8}_english_\d+)', fn_part)
        if unique_match:
            unique_debug += f" -> unique: {unique_match.group(1)}"
    
    filename = generate_filename(full_result, search_term, pattern)
    
    print(f"Result {i+1}:")
    print(f"  Date text: {result['date_text']}")
    print(f"  Parsed date: {parsed_date}")
    print(f"  URL: {result['url']}")
    print(f"  Extracted page: {page_number}")
    print(f"  Unique ID debug: {unique_debug}")
    print(f"  Generated filename: {filename}")
    print()

print("Issue Analysis:")
print("If all filenames are the same, the problem is likely:")
print("1. All page numbers are '1' (extraction issue)")
print("2. All dates are parsed the same (date parsing issue)")
print("3. All titles are the same (normal - same newspaper)")