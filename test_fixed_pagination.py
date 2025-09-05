#!/usr/bin/env python3
"""
Test the fixed AJAX pagination with proper JSON handling
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import html
import time
import json

class FixedPaginationTester:
    def __init__(self):
        self.base_url = "https://newburyport.advantage-preservation.com"
    
    def parse_search_results(self, html_content):
        """Parse search results from HTML content"""
        if isinstance(html_content, bytes):
            soup = BeautifulSoup(html_content, 'html.parser')
        else:
            soup = BeautifulSoup(html_content, 'html.parser')
        
        results = []
        
        # For AJAX responses, look directly for searchResultPanel divs
        result_panels = soup.find_all('div', class_='searchResultPanel')
        
        # If no direct panels, check for hidden results field (like in initial page)
        if not result_panels:
            hidden_results = soup.find('input', {'id': 'hdnbindresultSERPdatastr'})
            if hidden_results and hidden_results.get('value'):
                results_html = hidden_results['value']
                results_html = html.unescape(results_html)
                results_soup = BeautifulSoup(results_html, 'html.parser')
                result_panels = results_soup.find_all('div', class_='searchResultPanel')
        
        for panel in result_panels:
            try:
                title_elem = panel.find(['h3', 'h2'])
                if not title_elem:
                    continue
                    
                link_elem = title_elem.find('a')
                if not link_elem or 'href' not in link_elem.attrs:
                    continue
                
                title = link_elem.get_text(strip=True)
                url = link_elem['href']
                if not url.startswith('http'):
                    url = urljoin(self.base_url, url)
                
                # Extract date info
                date_text = ""
                all_text = panel.get_text()
                date_match = re.search(r'(\w+\s*,?\s*\w+\s+\d+\w*\s*,?\s*\d{4})', all_text)
                if date_match:
                    date_text = date_match.group(1)
                
                results.append({
                    'title': title,
                    'url': url,
                    'date_text': date_text
                })
                
            except Exception as e:
                print(f"Error parsing result panel: {e}")
                continue
        
        return results
    
    def test_fixed_pagination(self):
        """Test pagination with proper JSON handling"""
        search_term = "michael cashman"
        start_date = "01/01/1924"
        end_date = "04/28/1924"
        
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
        
        print(f"Testing fixed AJAX pagination: '{search_term}' ({start_date} to {end_date})")
        print("=" * 70)
        
        # Use the correct parameters from network trace
        qstr = "st=2071&i=f&d=01%2f01%2f1924-04%2f28%2f1924&bcn=1&e=michael+cashman&m=between&ord=e1"
        rurl = "/search?st=2071&i=f&d=01/01/1924-04/28/1924&bcn=1&e=michael%20cashman&m=between&ord=e1"
        
        ajax_url = f"{self.base_url}/SearchResults/SearchAsync"
        all_results = []
        
        # Test pages 1 and 2 (we know there are 2 pages from the debug)
        for page in [1, 2]:
            print(f"\nPage {page}:")
            
            timestamp = int(time.time() * 1000)
            ajax_params = {
                'Qstr': qstr,
                'RUrl': rurl,
                'Currentpagenumber': page,
                'resultCount': 15,
                '_': timestamp
            }
            
            response = session.get(ajax_url, params=ajax_params)
            response.raise_for_status()
            
            print(f"  Status: {response.status_code}")
            print(f"  Content-Type: {response.headers.get('content-type', 'unknown')}")
            
            # Parse JSON response
            try:
                json_response = response.json()
                print(f"  JSON response type: {type(json_response)}")
                
                if isinstance(json_response, str):
                    html_content = json_response
                    print(f"  HTML content length: {len(html_content)} characters")
                    
                    # Parse the HTML from JSON
                    page_results = self.parse_search_results(html_content)
                    
                    print(f"  Found {len(page_results)} results")
                    
                    if page_results:
                        print(f"    First: {page_results[0]['title'][:50]}...")
                        print(f"    Last: {page_results[-1]['title'][:50]}...")
                        
                        # Show unique identifiers to prove they're different
                        for i, result in enumerate(page_results[:3]):
                            # Extract unique part of URL
                            url_match = re.search(r'fn=([^&]+)', result['url'])
                            if url_match:
                                fn_part = url_match.group(1)
                                print(f"    {i+1}. Date: {result['date_text']} | ID: {fn_part[-20:]}")
                    
                    # Remove duplicates before adding
                    new_results = []
                    existing_urls = set(result['url'] for result in all_results)
                    
                    for result in page_results:
                        if result['url'] not in existing_urls:
                            new_results.append(result)
                            existing_urls.add(result['url'])
                    
                    all_results.extend(new_results)
                    print(f"  Added {len(new_results)} unique results (total: {len(all_results)})")
                    
                else:
                    print(f"  Unexpected JSON format: {type(json_response)}")
                    print(f"  Content preview: {str(json_response)[:200]}...")
                    
            except (json.JSONDecodeError, TypeError) as e:
                print(f"  JSON parsing failed: {e}")
                # Fall back to direct HTML parsing
                page_results = self.parse_search_results(response.content)
                print(f"  Fallback parsing found {len(page_results)} results")
            
            time.sleep(0.5)
        
        print(f"\n" + "=" * 70)
        print(f"FINAL RESULTS:")
        print(f"Expected: 15 results")
        print(f"Actually found: {len(all_results)} unique results")
        print(f"Success: {'✅ YES' if len(all_results) == 15 else '❌ NO'}")
        
        if len(all_results) > 0:
            print(f"\nAll results:")
            for i, result in enumerate(all_results):
                # Show more detail to verify uniqueness
                url_match = re.search(r'fn=([^&]+)', result['url'])
                fn_part = url_match.group(1)[-30:] if url_match else "unknown"
                print(f"  {i+1:2d}. {result['date_text'][:20]:<20} | {fn_part}")
        
        return len(all_results) == 15

def main():
    tester = FixedPaginationTester()
    try:
        success = tester.test_fixed_pagination()
        if success:
            print(f"\n🎉 Fixed pagination test PASSED!")
        else:
            print(f"\n❌ Fixed pagination test failed, but we got closer!")
        return success
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)