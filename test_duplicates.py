#!/usr/bin/env python3
"""
Test script to detect duplicate results in multi-page search
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import html
import time

class DuplicateDetector:
    def __init__(self):
        self.base_url = "https://newburyport.advantage-preservation.com"
    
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
                
                # Extract date information
                date_text = ""
                all_text = panel.get_text()
                date_match = re.search(r'(\w+\s*,?\s*\w+\s+\d+\w*\s*,?\s*\d{4})', all_text)
                if date_match:
                    date_text = date_match.group(1)
                
                # Extract page info from URL
                page_match = re.search(r'page\s*(\d+)', panel.get_text(), re.IGNORECASE)
                page_info = page_match.group(1) if page_match else "1"
                
                results.append({
                    'title': title,
                    'url': url,
                    'date_text': date_text,
                    'page_info': page_info,
                    'full_text': all_text[:100]  # First 100 chars for debugging
                })
                
            except Exception as e:
                print(f"Error parsing result panel: {e}")
                continue
        
        return results
    
    def test_duplicates(self):
        """Test for duplicate results in search"""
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
        
        print(f"Testing for duplicates: '{search_term}' ({start_date} to {end_date})")
        print("=" * 70)
        
        all_results = []
        search_url = f"{self.base_url}/search"
        
        # Test first few pages
        for page in range(1, 4):
            params = base_params.copy()
            if page > 1:
                params['page'] = page
                params['p'] = page
            
            try:
                print(f"\nPage {page}:")
                response = session.get(search_url, params=params)
                response.raise_for_status()
                
                page_results = self.parse_search_results(response.content)
                print(f"  Found {len(page_results)} results")
                
                if not page_results:
                    print("  No more results, stopping")
                    break
                
                # Add page number to each result for tracking
                for result in page_results:
                    result['source_page'] = page
                
                all_results.extend(page_results)
                time.sleep(0.5)
                
            except Exception as e:
                print(f"  Error retrieving page {page}: {e}")
                break
        
        print(f"\n" + "=" * 70)
        print(f"DUPLICATE ANALYSIS:")
        print(f"Total results collected: {len(all_results)}")
        
        # Check for duplicates by URL
        print(f"\n1. Checking for duplicate URLs...")
        url_counts = {}
        for result in all_results:
            url = result['url']
            if url in url_counts:
                url_counts[url].append(result)
            else:
                url_counts[url] = [result]
        
        duplicates_by_url = {url: results for url, results in url_counts.items() if len(results) > 1}
        
        if duplicates_by_url:
            print(f"   Found {len(duplicates_by_url)} duplicate URLs:")
            for url, results in duplicates_by_url.items():
                print(f"     URL: {url}")
                for result in results:
                    print(f"       - Page {result['source_page']}: {result['date_text']} | {result['title']}")
        else:
            print(f"   No duplicate URLs found")
        
        # Check for duplicates by title + date
        print(f"\n2. Checking for duplicate title + date combinations...")
        title_date_counts = {}
        for result in all_results:
            key = f"{result['title']}|{result['date_text']}"
            if key in title_date_counts:
                title_date_counts[key].append(result)
            else:
                title_date_counts[key] = [result]
        
        duplicates_by_content = {key: results for key, results in title_date_counts.items() if len(results) > 1}
        
        if duplicates_by_content:
            print(f"   Found {len(duplicates_by_content)} duplicate title+date combinations:")
            for key, results in duplicates_by_content.items():
                title, date = key.split('|')
                print(f"     {title} - {date}")
                for result in results:
                    print(f"       - Page {result['source_page']}: {result['url']}")
        else:
            print(f"   No duplicate title+date combinations found")
        
        # Calculate unique count
        unique_urls = set(result['url'] for result in all_results)
        unique_title_dates = set(f"{result['title']}|{result['date_text']}" for result in all_results)
        
        print(f"\n3. Summary:")
        print(f"   Total results: {len(all_results)}")
        print(f"   Unique URLs: {len(unique_urls)}")
        print(f"   Unique title+date combinations: {len(unique_title_dates)}")
        print(f"   Expected from website: 15")
        
        return all_results, duplicates_by_url, duplicates_by_content

def main():
    detector = DuplicateDetector()
    try:
        results, url_dups, content_dups = detector.test_duplicates()
        
        if url_dups or content_dups:
            print(f"\n❌ Duplicates detected! This explains the count discrepancy.")
        else:
            print(f"\n🤔 No obvious duplicates found. The count difference might be due to:")
            print(f"   - Different search parameters between website and app")
            print(f"   - Pagination artifacts")
            print(f"   - Date range interpretation differences")
        
        return True
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)