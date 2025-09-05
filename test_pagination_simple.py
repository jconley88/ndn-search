#!/usr/bin/env python3
"""
Simple test script to verify multi-page search functionality without GUI
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import html
import time

class SimplePaginationTester:
    def __init__(self):
        self.base_url = "https://newburyport.advantage-preservation.com"
    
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
                        print(f"  Found page link: {text} -> page {page_num}")
                    except ValueError:
                        continue
                
                # Also check href for page parameters
                if 'page=' in href or 'p=' in href:
                    page_match = re.search(r'(?:page|p)=(\d+)', href)
                    if page_match:
                        try:
                            page_num = int(page_match.group(1))
                            max_page = max(max_page, page_num)
                            print(f"  Found page parameter in href: {href} -> page {page_num}")
                        except ValueError:
                            continue
            
            # Look for "of X pages" or similar text
            page_info_text = soup.get_text()
            page_info_match = re.search(r'(?:page\s+\d+\s+of\s+(\d+)|(\d+)\s+pages?)', page_info_text, re.IGNORECASE)
            if page_info_match:
                try:
                    total_from_text = int(page_info_match.group(1) or page_info_match.group(2))
                    max_page = max(max_page, total_from_text)
                    print(f"  Found page info in text: {page_info_match.group(0)} -> {total_from_text} pages")
                except (ValueError, TypeError):
                    pass
            
            # Look for results count pattern like "Showing 1 - 10 of 44 results"
            results_match = re.search(r'showing\s+\d+\s*-\s*\d+\s+of\s+(\d+)\s+results', page_info_text, re.IGNORECASE)
            if results_match:
                try:
                    total_results = int(results_match.group(1))
                    # Assume 10 results per page
                    calculated_pages = (total_results + 9) // 10
                    max_page = max(max_page, calculated_pages)
                    print(f"  Found results count: {results_match.group(0)} -> calculated {calculated_pages} pages")
                except ValueError:
                    pass
            
            return max_page if max_page > 1 else None
            
        except Exception as e:
            print(f"Error detecting total pages: {e}")
            return None
    
    def parse_search_results(self, html_content):
        """Parse search results from HTML content"""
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
                
                results.append({
                    'title': title,
                    'url': url
                })
                
            except Exception as e:
                print(f"Error parsing result panel: {e}")
                continue
        
        return results, total_pages
    
    def test_pagination(self):
        """Test the multi-page search functionality"""
        search_term = "michael cashman"
        start_date = "01/01/1924"
        end_date = "06/30/1924"
        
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
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://newburyport.advantage-preservation.com/advancesearch',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        print(f"Testing pagination for search: '{search_term}' ({start_date} to {end_date})")
        print("=" * 70)
        
        # Start with page 1 to get initial results and pagination info
        all_results = []
        page = 1
        max_pages = 10  # Limit for testing
        search_url = f"{self.base_url}/search"
        
        while page <= max_pages:
            # Add page parameter to search
            params = base_params.copy()
            if page > 1:
                # Try common pagination parameter names
                params['page'] = page
                params['p'] = page
            
            try:
                print(f"\nPage {page}:")
                print(f"  URL: {search_url}")
                print(f"  Params: {params}")
                
                response = session.get(search_url, params=params)
                response.raise_for_status()
                
                print(f"  Status: {response.status_code}")
                print(f"  Final URL: {response.url}")
                
                # Parse results from this page
                page_results, total_pages = self.parse_search_results(response.content)
                
                print(f"  Found {len(page_results)} results on this page")
                if total_pages:
                    print(f"  Detected total pages: {total_pages}")
                
                if not page_results:
                    print("  No more results, stopping")
                    break
                
                all_results.extend(page_results)
                
                # Update total pages estimate from pagination info if available
                if total_pages and total_pages < max_pages:
                    max_pages = total_pages
                    print(f"  Updated max pages to: {max_pages}")
                
                page += 1
                
                # Small delay to be respectful to the server
                time.sleep(0.5)
                
            except Exception as e:
                print(f"  Error retrieving page {page}: {e}")
                # If we're on page 1, re-raise the error
                if page == 1:
                    raise
                # For subsequent pages, just stop pagination
                break
        
        print(f"\n" + "=" * 70)
        print(f"FINAL RESULTS:")
        print(f"Total results found: {len(all_results)} across {page-1} pages")
        
        if all_results:
            print(f"\nFirst 10 results:")
            for i, result in enumerate(all_results[:10]):
                print(f"  {i+1}. {result['title']}")
            
            if len(all_results) > 10:
                print(f"  ... and {len(all_results) - 10} more results")
        
        return all_results

def main():
    tester = SimplePaginationTester()
    try:
        results = tester.test_pagination()
        print(f"\n✅ Test completed successfully! Found {len(results)} total results.")
        return True
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)