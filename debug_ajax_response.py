#!/usr/bin/env python3
"""
Debug the AJAX response to see what it contains
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
import time

def debug_ajax_response():
    """Debug what the AJAX endpoint returns"""
    
    # Get initial search page first
    search_url = "https://newburyport.advantage-preservation.com/search"
    params = {
        'i': 'f',
        'd': '01/01/1924-04/28/1924',
        'e': 'michael cashman',
        'm': 'between',
        'ord': 'e1',
        'bcn': '1'
    }
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://newburyport.advantage-preservation.com/advancesearch',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    })
    
    print("Getting initial search page...")
    initial_response = session.get(search_url, params=params)
    initial_soup = BeautifulSoup(initial_response.content, 'html.parser')
    
    # Extract the exact parameters from the network trace you provided
    # Based on your trace:
    # Qstr=st%3d2071%26i%3df%26d%3d01%252f01%252f1924-04%252f28%252f1924%26bcn%3d1%26e%3dmichael%2bcashman%26m%3dbetween%26ord%3de1
    # RUrl=%2fsearch%3fst%3d2071%26i%3df%26d%3d01%2f01%2f1924-04%2f28%2f1924%26bcn%3d1%26e%3dmichael%2520cashman%26m%3dbetween%26ord%3de1
    
    qstr = "st=2071&i=f&d=01%2f01%2f1924-04%2f28%2f1924&bcn=1&e=michael+cashman&m=between&ord=e1"
    rurl = "/search?st=2071&i=f&d=01/01/1924-04/28/1924&bcn=1&e=michael%20cashman&m=between&ord=e1"
    
    ajax_url = "https://newburyport.advantage-preservation.com/SearchResults/SearchAsync"
    
    # Test both pages with the exact format from your network trace
    for page_num in [1, 2]:
        print(f"\n" + "="*60)
        print(f"Testing page {page_num} with network trace parameters...")
        
        timestamp = int(time.time() * 1000)
        ajax_params = {
            'Qstr': qstr,
            'RUrl': rurl,
            'Currentpagenumber': page_num,
            'resultCount': 15,
            '_': timestamp
        }
        
        print(f"URL: {ajax_url}")
        print(f"Parameters: {ajax_params}")
        
        # Make the AJAX request
        response = session.get(ajax_url, params=ajax_params)
        
        print(f"Status: {response.status_code}")
        print(f"Response length: {len(response.text)} characters")
        print(f"Content-Type: {response.headers.get('content-type', 'unknown')}")
        
        # Show first 500 characters of response
        content_preview = response.text[:500]
        print(f"Content preview (first 500 chars):")
        print("-" * 40)
        print(content_preview)
        print("-" * 40)
        
        # Try to parse as HTML and look for results
        try:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for search result panels
            result_panels = soup.find_all('div', class_='searchResultPanel')
            print(f"Found {len(result_panels)} searchResultPanel divs")
            
            # Look for hidden results field
            hidden_results = soup.find('input', {'id': 'hdnbindresultSERPdatastr'})
            if hidden_results and hidden_results.get('value'):
                print(f"Found hidden results field with {len(hidden_results.get('value'))} characters")
            else:
                print("No hidden results field found")
            
            # Look for any divs
            all_divs = soup.find_all('div')
            print(f"Total divs found: {len(all_divs)}")
            
            # Look for any text that might contain "Newburyport" or "Herald"
            text_content = soup.get_text()
            if "Newburyport" in text_content or "Herald" in text_content:
                print("✅ Found newspaper-related text in response")
                # Show context around matches
                import re
                matches = list(re.finditer(r'.{0,50}(Newburyport|Herald).{0,50}', text_content, re.IGNORECASE))
                for i, match in enumerate(matches[:3]):  # Show first 3 matches
                    print(f"  Match {i+1}: ...{match.group(0)}...")
            else:
                print("❌ No newspaper-related text found")
                
        except Exception as e:
            print(f"Error parsing response: {e}")
        
        # Save the full response for inspection
        with open(f'ajax_page_{page_num}_response.html', 'w') as f:
            f.write(response.text)
        print(f"Full response saved to ajax_page_{page_num}_response.html")

def main():
    try:
        debug_ajax_response()
        return True
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)