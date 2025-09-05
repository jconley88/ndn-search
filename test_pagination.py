#!/usr/bin/env python3
"""
Test script to verify multi-page search functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newspaper_searcher import NewspaperSearcher
import tkinter as tk

def test_pagination():
    """Test the multi-page search functionality"""
    print("Testing multi-page search functionality...")
    
    # Create a simple root window (we won't show it)
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    # Create searcher instance
    searcher = NewspaperSearcher(root)
    
    # Set up search parameters for a 6-month range to ensure multiple pages
    searcher.search_term.set("michael cashman")
    
    # Use the date entry widgets directly
    if hasattr(searcher, 'start_date_picker'):
        # Set start date to 01/01/1924
        searcher.start_date_picker.delete(0, tk.END)
        searcher.start_date_picker.insert(0, "01/01/1924")
        
        # Set end date to 06/30/1924
        searcher.end_date_picker.delete(0, tk.END)
        searcher.end_date_picker.insert(0, "06/30/1924")
    
    print(f"Search term: {searcher.search_term.get()}")
    print("Date range: 01/01/1924 to 06/30/1924")
    print("Starting search...")
    
    try:
        # Perform the search
        results = searcher.perform_search()
        
        print(f"\n✅ Search completed successfully!")
        print(f"Total results found: {len(results)}")
        
        if results:
            print(f"\nFirst 5 results:")
            for i, result in enumerate(results[:5]):
                print(f"  {i+1}. {result['title']} - {result['date']} (Page {result['page']})")
            
            if len(results) > 5:
                print(f"  ... and {len(results) - 5} more results")
        
        return True
        
    except Exception as e:
        print(f"❌ Search failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        root.destroy()

if __name__ == "__main__":
    success = test_pagination()
    exit(0 if success else 1)