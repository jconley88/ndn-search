#!/usr/bin/env python3
"""
Test the unique ID extraction from URLs
"""

import re

sample_urls = [
    'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240121_english_1&df=1&dt=8&cid=2710',
    'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240103_english_3&df=1&dt=8&cid=2710',
    'https://newburyport.advantage-preservation.com/viewer/?i=f&by=1924&bdd=1920&d=01011924-01311924&e=michael%20cashman&m=between&ord=e1&fn=newburyport_daily_news_and_newburyport_herald_usa_massachusetts_newburyport_19240107_english_1&df=1&dt=8&cid=2710'
]

print("Testing unique ID extraction:")
print("=" * 50)

for i, url in enumerate(sample_urls):
    print(f"URL {i+1}: {url}")
    
    # Extract fn parameter
    fn_match = re.search(r'fn=([^&]+)', url)
    if fn_match:
        fn_part = fn_match.group(1)
        print(f"  fn parameter: {fn_part}")
        
        # Look for the date and page pattern
        unique_match = re.search(r'(\d{8}_english_\d+)', fn_part)
        if unique_match:
            unique_id = unique_match.group(1)
            print(f"  Extracted unique ID: {unique_id}")
        else:
            print("  No unique pattern found")
    else:
        print("  No fn parameter found")
    print()