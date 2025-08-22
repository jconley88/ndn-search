#!/usr/bin/env python3
"""
Test script to debug PDF download functionality
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

def test_pdf_download():
    """Test accessing a viewer page and finding PDF download options"""
    
    # This is one of the viewer URLs from our search results
    viewer_url = "https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240121_english_1&df=1&dt=8&cid=2710"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://newburyport.advantage-preservation.com/search'
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    print("Testing PDF download...")
    print(f"Viewer URL: {viewer_url}")
    
    try:
        # Visit the viewer page
        response = session.get(viewer_url)
        print(f"Status Code: {response.status_code}")
        print(f"Final URL: {response.url}")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for download links or buttons
            download_links = soup.find_all('a', href=True)
            pdf_links = [link for link in download_links if 'pdf' in link['href'].lower() or 'download' in link.get_text().lower()]
            
            print(f"Found {len(pdf_links)} potential PDF download links:")
            for link in pdf_links[:5]:  # Show first 5
                print(f"  - Text: {link.get_text().strip()}")
                print(f"    Href: {link['href']}")
            
            # Look for iframe or embedded content
            iframes = soup.find_all('iframe')
            print(f"Found {len(iframes)} iframes:")
            for iframe in iframes:
                src = iframe.get('src')
                if src:
                    print(f"  - Iframe src: {src}")
            
            # Look for JavaScript that might handle downloads
            scripts = soup.find_all('script')
            pdf_script_count = 0
            for script in scripts:
                if script.string and 'pdf' in script.string.lower():
                    pdf_script_count += 1
                    print(f"  - Found PDF-related script: {script.string[:100]}...")
            
            print(f"Found {pdf_script_count} scripts mentioning PDF")
            
            # Look for form elements that might trigger downloads
            forms = soup.find_all('form')
            print(f"Found {len(forms)} forms")
            
            # Try to find any download buttons or controls
            download_buttons = soup.find_all(['button', 'input'], string=re.compile(r'download|pdf', re.IGNORECASE))
            print(f"Found {len(download_buttons)} download-related buttons")
            
            # Save the viewer page for inspection
            with open('debug_viewer.html', 'w') as f:
                f.write(response.text)
            print("Viewer page saved to debug_viewer.html")
            
            return True
        else:
            print(f"Failed to access viewer page: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_pdf_download()