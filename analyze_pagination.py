#!/usr/bin/env python3
"""
Analyze the actual pagination mechanism used by the website
"""

import requests
from bs4 import BeautifulSoup
import re

def analyze_pagination():
    """Analyze how pagination actually works on the website"""
    
    # Search that should have multiple pages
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
    
    print("Analyzing pagination mechanism...")
    print("=" * 60)
    
    response = session.get(search_url, params=params)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    print(f"1. Page title: {soup.find('title').get_text() if soup.find('title') else 'No title'}")
    print(f"2. URL: {response.url}")
    
    # Look for pagination-related elements
    print(f"\n3. Pagination elements:")
    
    # Find all links that might be pagination
    page_links = soup.find_all('a', href=True)
    pagination_links = []
    
    for link in page_links:
        href = link.get('href', '')
        text = link.get_text(strip=True)
        
        # Look for numeric page links or navigation
        if (text.isdigit() or 
            text.lower() in ['next', 'previous', 'prev', '>', '<', '>>','<<', 'more'] or
            'page' in href.lower() or
            re.search(r'\d+', href)):
            pagination_links.append({
                'text': text,
                'href': href,
                'full_url': f"https://newburyport.advantage-preservation.com{href}" if href.startswith('/') else href
            })
    
    if pagination_links:
        print(f"   Found {len(pagination_links)} potential pagination links:")
        for i, link in enumerate(pagination_links):
            print(f"     {i+1}. Text: '{link['text']}' | Href: {link['href']}")
    else:
        print("   No obvious pagination links found")
    
    # Look for JavaScript pagination
    print(f"\n4. JavaScript analysis:")
    scripts = soup.find_all('script')
    pagination_js = []
    
    for script in scripts:
        if script.string:
            script_content = script.string.lower()
            if any(keyword in script_content for keyword in ['page', 'pagination', 'next', 'paging']):
                # Extract relevant lines
                lines = script.string.split('\n')
                relevant_lines = [line.strip() for line in lines 
                                if any(keyword in line.lower() for keyword in ['page', 'pagination', 'next', 'paging'])]
                if relevant_lines:
                    pagination_js.extend(relevant_lines[:5])  # First 5 relevant lines
    
    if pagination_js:
        print(f"   Found {len(pagination_js)} relevant JS lines:")
        for line in pagination_js[:10]:  # Show first 10 lines
            print(f"     {line}")
    else:
        print("   No pagination-related JavaScript found")
    
    # Look for form elements that might control pagination
    print(f"\n5. Form elements:")
    forms = soup.find_all('form')
    for i, form in enumerate(forms):
        print(f"   Form {i+1}:")
        print(f"     Action: {form.get('action', 'No action')}")
        print(f"     Method: {form.get('method', 'No method')}")
        
        inputs = form.find_all(['input', 'select'])
        for input_elem in inputs:
            if input_elem.get('name'):
                print(f"     Input: {input_elem.get('name')} = {input_elem.get('value', 'No value')} (type: {input_elem.get('type', 'unknown')})")
    
    # Look for hidden elements that might contain pagination state
    print(f"\n6. Hidden elements:")
    hidden_inputs = soup.find_all('input', {'type': 'hidden'})
    for hidden in hidden_inputs:
        name = hidden.get('name', 'No name')
        value = hidden.get('value', 'No value')
        if any(keyword in name.lower() for keyword in ['page', 'offset', 'start', 'index', 'count']):
            print(f"   {name} = {value}")
    
    # Look for result count information
    print(f"\n7. Result count information:")
    text_content = soup.get_text()
    result_patterns = [
        r'showing\s+(\d+)\s*-\s*(\d+)\s+of\s+(\d+)\s+results',
        r'(\d+)\s*-\s*(\d+)\s+of\s+(\d+)',
        r'page\s+(\d+)\s+of\s+(\d+)',
        r'results\s+(\d+)\s*-\s*(\d+)\s+of\s+(\d+)'
    ]
    
    for pattern in result_patterns:
        match = re.search(pattern, text_content, re.IGNORECASE)
        if match:
            print(f"   Found: {match.group(0)}")
            print(f"   Groups: {match.groups()}")
            break
    else:
        print("   No result count pattern found")
    
    # Save the HTML for manual inspection
    with open('pagination_analysis.html', 'w') as f:
        f.write(response.text)
    print(f"\n8. Full HTML saved to 'pagination_analysis.html' for manual inspection")
    
    return pagination_links

def main():
    try:
        links = analyze_pagination()
        print(f"\n" + "=" * 60)
        print(f"ANALYSIS COMPLETE")
        
        if links:
            print(f"Next step: Test the actual pagination URLs found to see if they work correctly")
        else:
            print(f"No pagination links found - the website might use JavaScript pagination")
            print(f"or might not actually have pagination for this search")
        
        return True
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)