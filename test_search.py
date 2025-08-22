#!/usr/bin/env python3
"""
Quick test script for the search functionality
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
from datetime import datetime

def test_search():
    """Test the search functionality directly"""
    base_url = "https://newburyport.advantage-preservation.com"
    search_url = f"{base_url}/search"
    
    params = {
        'i': 'f',
        'd': '01/01/1924-01/31/1924',
        'e': 'michael cashman',
        'm': 'between',
        'ord': 'e1',
        'bcn': '1'
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://newburyport.advantage-preservation.com/advancesearch',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    print("Testing search...")
    print(f"URL: {search_url}")
    print(f"Params: {params}")
    
    try:
        response = session.get(search_url, params=params)
        print(f"Status Code: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Check for results in hidden field
            hidden_results = soup.find('input', {'id': 'hdnbindresultSERPdatastr'})
            if hidden_results and hidden_results.get('value'):
                import html
                results_html = html.unescape(hidden_results['value'])
                results_soup = BeautifulSoup(results_html, 'html.parser')
                result_panels = results_soup.find_all('div', class_='searchResultPanel')
                print(f"Found {len(result_panels)} search result panels in hidden field")
                
                # Show first result as example
                if result_panels:
                    first_result = result_panels[0]
                    title_elem = first_result.find('h2')
                    if title_elem:
                        link = title_elem.find('a')
                        if link:
                            print(f"First result: {link.get_text().strip()}")
                            print(f"URL: {link['href']}")
            else:
                # Check for search result panels directly
                result_panels = soup.find_all('div', class_='searchResultPanel')
                print(f"Found {len(result_panels)} search result panels (direct)")
            
            # Check for any links that might be results
            all_links = soup.find_all('a', href=True)
            viewer_links = [link for link in all_links if 'viewer' in link['href']]
            print(f"Found {len(viewer_links)} viewer links")
            
            # Show some of the page content for debugging
            title = soup.find('title')
            print(f"Page title: {title.get_text() if title else 'No title'}")
            
            # Look for any error messages
            error_divs = soup.find_all('div', class_=re.compile(r'error|warning|message'))
            if error_divs:
                print("Found potential error messages:")
                for div in error_divs:
                    print(f"  - {div.get_text().strip()}")
            
            # Debug: Look for any divs that might contain results
            all_divs = soup.find_all('div')
            print(f"Total divs found: {len(all_divs)}")
            
            # Look for results containers
            result_containers = soup.find_all('div', class_=re.compile(r'result|search'))
            print(f"Potential result containers: {len(result_containers)}")
            for container in result_containers[:3]:  # Show first 3
                classes = container.get('class', [])
                print(f"  - Container with classes: {classes}")
                print(f"    Text preview: {container.get_text()[:100]}...")
            
            # Look for any forms or indications of what went wrong
            forms = soup.find_all('form')
            print(f"Forms found: {len(forms)}")
            
            # Look for any links that contain "viewer" or similar
            all_links = soup.find_all('a', href=True)
            print(f"Total links: {len(all_links)}")
            
            # Save a snippet of the HTML for inspection
            with open('debug_response.html', 'w') as f:
                f.write(response.text)
            print("Full HTML response saved to debug_response.html")
            
            return True
        else:
            print(f"Request failed with status {response.status_code}")
            print(f"Response text: {response.text[:500]}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_search()