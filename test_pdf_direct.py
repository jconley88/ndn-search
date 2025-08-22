#!/usr/bin/env python3
"""
Test direct PDF download using the discovered URL pattern
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, parse_qs, urlparse
import re

def extract_pdf_url_from_iframe(iframe_src, base_url):
    """Extract the direct PDF URL from iframe src"""
    
    # The iframe src contains the PDF URL: /viewer/GetPdfFile?71949122
    # Look for this pattern in the URL
    pdf_match = re.search(r'/viewer/GetPdfFile\?(\d+)', iframe_src)
    if pdf_match:
        pdf_id = pdf_match.group(1)
        pdf_url = f"{base_url}/viewer/GetPdfFile?{pdf_id}"
        return pdf_url
    
    return None

def test_direct_pdf_download():
    """Test downloading PDF directly using the discovered pattern"""
    
    viewer_url = "https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240121_english_1&df=1&dt=8&cid=2710"
    base_url = "https://newburyport.advantage-preservation.com"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://newburyport.advantage-preservation.com/search'
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    print("Testing direct PDF download...")
    
    try:
        # Step 1: Get the viewer page to extract the PDF URL
        print("Step 1: Getting viewer page...")
        viewer_response = session.get(viewer_url)
        print(f"Viewer status: {viewer_response.status_code}")
        
        if viewer_response.status_code == 200:
            soup = BeautifulSoup(viewer_response.content, 'html.parser')
            
            # Find the iframe
            iframe = soup.find('iframe')
            if iframe and iframe.get('src'):
                iframe_src = iframe['src']
                print(f"Found iframe src: {iframe_src}")
                
                # Extract PDF URL
                pdf_url = extract_pdf_url_from_iframe(iframe_src, base_url)
                if pdf_url:
                    print(f"Extracted PDF URL: {pdf_url}")
                    
                    # Step 2: Try to download the PDF
                    print("Step 2: Attempting PDF download...")
                    
                    # Update headers for PDF download
                    session.headers.update({
                        'Accept': 'application/pdf,*/*',
                        'Referer': viewer_url
                    })
                    
                    pdf_response = session.get(pdf_url, stream=True)
                    print(f"PDF download status: {pdf_response.status_code}")
                    print(f"Content-Type: {pdf_response.headers.get('content-type', 'unknown')}")
                    print(f"Content-Length: {pdf_response.headers.get('content-length', 'unknown')}")
                    
                    if pdf_response.status_code == 200:
                        # Check if it's actually a PDF
                        content_type = pdf_response.headers.get('content-type', '').lower()
                        if 'pdf' in content_type or pdf_response.content[:4] == b'%PDF':
                            # Save the PDF
                            with open('test_download.pdf', 'wb') as f:
                                for chunk in pdf_response.iter_content(chunk_size=8192):
                                    if chunk:
                                        f.write(chunk)
                            
                            print("✅ PDF downloaded successfully as test_download.pdf")
                            return True
                        else:
                            print(f"❌ Response is not a PDF. Content type: {content_type}")
                            print(f"First 100 chars: {pdf_response.text[:100] if pdf_response.text else 'No text content'}")
                    else:
                        print(f"❌ PDF download failed with status {pdf_response.status_code}")
                        print(f"Response: {pdf_response.text[:200]}")
                else:
                    print("❌ Could not extract PDF URL from iframe")
            else:
                print("❌ No iframe found in viewer page")
        else:
            print(f"❌ Failed to get viewer page: {viewer_response.status_code}")
        
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_direct_pdf_download()