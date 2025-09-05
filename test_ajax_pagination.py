#!/usr/bin/env python3
"""
Test the new AJAX-based pagination functionality
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
import re
import html
import time

class AjaxPaginationTester:
    def __init__(self):
        self.base_url = "https://newburyport.advantage-preservation.com"
    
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
            if current_url and current_url.get('value'):
                full_url = current_url.get('value')
                # Extract query string from URL
                parsed = urlparse(full_url)
                query_params = parse_qs(parsed.query)
                
                # Build Qstr (encoded query string) - need to add state parameter
                qstr_params = []
                if 'i' in query_params:
                    qstr_params.append(f"i={query_params['i'][0]}")
                if 'd' in query_params:
                    qstr_params.append(f"d={query_params['d'][0].replace('/', '%252f')}")  # Double encode for AJAX
                if 'e' in query_params:
                    qstr_params.append(f"e={query_params['e'][0].replace(' ', '%2b')}")
                if 'm' in query_params:
                    qstr_params.append(f"m={query_params['m'][0]}")
                if 'ord' in query_params:
                    qstr_params.append(f"ord={query_params['ord'][0]}")
                if 'bcn' in query_params:
                    qstr_params.append(f"bcn={query_params['bcn'][0]}")
                
                # Add state parameter (found in hidden field)
                state_elem = soup.find('input', {'name': 'Location.StateId'})
                if state_elem and state_elem.get('value'):
                    qstr_params.insert(0, f"st={state_elem.get('value')}")
                
                qstr = '&'.join(qstr_params)
                
                # Build RUrl (return URL) - based on network trace pattern
                rurl_params = []
                if state_elem and state_elem.get('value'):
                    rurl_params.append(f"st={state_elem.get('value')}")
                if 'i' in query_params:
                    rurl_params.append(f"i={query_params['i'][0]}")
                if 'd' in query_params:
                    rurl_params.append(f"d={query_params['d'][0].replace('/', '%2f')}")
                if 'bcn' in query_params:
                    rurl_params.append(f"bcn={query_params['bcn'][0]}")
                if 'e' in query_params:
                    rurl_params.append(f"e={query_params['e'][0].replace(' ', '%20')}")
                if 'm' in query_params:
                    rurl_params.append(f"m={query_params['m'][0]}")
                if 'ord' in query_params:
                    rurl_params.append(f"ord={query_params['ord'][0]}")
                
                rurl = '/search?' + '&'.join(rurl_params)
                
                return {
                    'total_results': total_results,
                    'total_pages': total_pages,
                    'qstr': qstr,
                    'rurl': rurl
                }
            
            return None
            
        except Exception as e:
            print(f"Error extracting pagination info: {e}")
            return None
    
    def parse_search_results(self, html_content):
        """Parse search results from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        results = []
        
        # Check for results in the hidden input field
        hidden_results = soup.find('input', {'id': 'hdnbindresultSERPdatastr'})
        if hidden_results and hidden_results.get('value'):
            results_html = hidden_results['value']
            results_html = html.unescape(results_html)
            results_soup = BeautifulSoup(results_html, 'html.parser')
            result_panels = results_soup.find_all('div', class_='searchResultPanel')
        else:
            result_panels = soup.find_all('div', class_='searchResultPanel')
        
        for panel in result_panels:
            try:
                title_elem = panel.find(['h3', 'h2'])
                if not title_elem:
                    continue
                    
                link_elem = title_elem.find('a')
                if not link_elem or 'href' not in link_elem.attrs:
                    continue
                
                title = link_elem.get_text(strip=True)
                url = urljoin(self.base_url, link_elem['href'])
                
                results.append({
                    'title': title,
                    'url': url
                })
                
            except Exception as e:
                print(f"Error parsing result panel: {e}")
                continue
        
        return results
    
    def test_ajax_pagination(self):
        """Test the new AJAX-based pagination functionality"""
        search_term = "michael cashman"
        start_date = "01/01/1924"
        end_date = "04/28/1924"
        
        base_params = {
            'i': 'f',
            'd': f"{start_date}-{end_date}",
            'e': search_term,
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
        
        print(f"Testing AJAX pagination: '{search_term}' ({start_date} to {end_date})")
        print("=" * 70)
        
        # Step 1: Get initial search page
        search_url = f"{self.base_url}/search"
        print(f"\nStep 1: Getting initial search page...")
        initial_response = session.get(search_url, params=base_params)
        initial_response.raise_for_status()
        
        initial_soup = BeautifulSoup(initial_response.content, 'html.parser')
        
        # Step 2: Extract pagination info
        print(f"Step 2: Extracting pagination info...")
        pagination_info = self.extract_pagination_info(initial_soup)
        
        if not pagination_info:
            print("❌ Could not extract pagination info")
            return False
        
        total_results = pagination_info.get('total_results', 0)
        total_pages = pagination_info.get('total_pages', 1)
        qstr = pagination_info.get('qstr', '')
        rurl = pagination_info.get('rurl', '')
        
        print(f"   Total results: {total_results}")
        print(f"   Total pages: {total_pages}")
        print(f"   Qstr: {qstr}")
        print(f"   RUrl: {rurl}")
        
        # Step 3: Get results from each page
        ajax_url = f"{self.base_url}/SearchResults/SearchAsync"
        all_results = []
        
        for page in range(1, total_pages + 1):
            print(f"\nStep 3.{page}: Getting page {page}...")
            
            if page == 1:
                # Use initial page results
                page_results = self.parse_search_results(initial_response.content)
            else:
                # Use AJAX for subsequent pages
                timestamp = int(time.time() * 1000)
                ajax_params = {
                    'Qstr': qstr,
                    'RUrl': rurl,
                    'Currentpagenumber': page,
                    'resultCount': total_results,
                    '_': timestamp
                }
                
                print(f"   AJAX URL: {ajax_url}")
                print(f"   AJAX params: {ajax_params}")
                
                response = session.get(ajax_url, params=ajax_params)
                response.raise_for_status()
                
                print(f"   Response status: {response.status_code}")
                
                page_results = self.parse_search_results(response.content)
            
            print(f"   Found {len(page_results)} results on page {page}")
            
            if page_results:
                print(f"   First result: {page_results[0]['title']}")
                print(f"   Last result: {page_results[-1]['title']}")
            
            # Check for duplicates before adding
            new_results = []
            existing_urls = set(result['url'] for result in all_results)
            
            for result in page_results:
                if result['url'] not in existing_urls:
                    new_results.append(result)
                    existing_urls.add(result['url'])
            
            all_results.extend(new_results)
            print(f"   Added {len(new_results)} unique results (total: {len(all_results)})")
            
            time.sleep(0.5)  # Be respectful
        
        print(f"\n" + "=" * 70)
        print(f"FINAL RESULTS:")
        print(f"Expected: {total_results} results")
        print(f"Actually found: {len(all_results)} unique results")
        print(f"Match: {'✅ YES' if len(all_results) == total_results else '❌ NO'}")
        
        if len(all_results) > 0:
            print(f"\nFirst 5 results:")
            for i, result in enumerate(all_results[:5]):
                print(f"  {i+1}. {result['title']}")
        
        return len(all_results) == total_results

def main():
    tester = AjaxPaginationTester()
    try:
        success = tester.test_ajax_pagination()
        if success:
            print(f"\n✅ AJAX pagination test passed!")
        else:
            print(f"\n❌ AJAX pagination test failed!")
        return success
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)