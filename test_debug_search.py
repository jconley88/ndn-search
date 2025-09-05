#!/usr/bin/env python3
"""
Test the search with debugging to see what's happening
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newspaper_searcher import NewspaperSearcher
import tkinter as tk

def test_debug_search():
    """Test the search functionality with debugging"""
    print("Testing search functionality with debugging...")
    
    # Create a simple root window (we won't show it)
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    # Create searcher instance
    searcher = NewspaperSearcher(root)
    
    # Set up search parameters for the test case we know should work
    searcher.search_term.set("michael cashman")
    
    # Use the date entry widgets directly
    if hasattr(searcher, 'start_date_picker'):
        # Set start date to 01/01/1924
        searcher.start_date_picker.delete(0, tk.END)
        searcher.start_date_picker.insert(0, "01/01/1924")
        
        # Set end date to 04/28/1924 (the test case that should return 15 results)
        searcher.end_date_picker.delete(0, tk.END)
        searcher.end_date_picker.insert(0, "04/28/1924")
    
    print(f"Search term: {searcher.search_term.get()}")
    print("Date range: 01/01/1924 to 04/28/1924")
    print("Expected: 15 results across 2 pages")
    print("\nStarting search with debugging...")
    print("=" * 60)
    
    try:
        # Perform the search
        results = searcher.perform_search()
        
        print("=" * 60)
        print(f"🔍 FINAL SEARCH RESULTS:")
        print(f"Total results found: {len(results)}")
        print(f"Expected: 15 results")
        print(f"Match: {'✅ YES' if len(results) == 15 else '❌ NO'}")
        
        if results:
            print(f"\nFirst 5 results:")
            for i, result in enumerate(results[:5]):
                print(f"  {i+1}. {result['title']} - {result['date']} (Page {result['page']})")
            
            if len(results) > 5:
                print(f"  ... and {len(results) - 5} more results")
            
            # Show unique URLs to verify no duplicates
            unique_urls = set(result['url'] for result in results)
            print(f"\nUnique URLs: {len(unique_urls)} (should match total results)")
        
        return len(results) == 15
        
    except Exception as e:
        print(f"❌ Search failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        root.destroy()

if __name__ == "__main__":
    success = test_debug_search()
    exit(0 if success else 1)