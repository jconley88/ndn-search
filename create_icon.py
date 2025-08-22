#!/usr/bin/env python3
"""
Simple script to create an application icon for the Newspaper Searcher app
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    def create_app_icon():
        """Create a simple app icon"""
        # Create a 512x512 image with a newspaper theme
        size = 512
        img = Image.new('RGBA', (size, size), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        # Background circle
        margin = 20
        circle_bounds = [margin, margin, size-margin, size-margin]
        draw.ellipse(circle_bounds, fill=(41, 128, 185), outline=(52, 73, 94), width=8)
        
        # Newspaper icon elements
        # Main newspaper rectangle
        paper_margin = 80
        paper_width = size - (paper_margin * 2)
        paper_height = int(paper_width * 1.3)
        paper_x = paper_margin
        paper_y = (size - paper_height) // 2
        
        # Paper background
        draw.rectangle([paper_x, paper_y, paper_x + paper_width, paper_y + paper_height], 
                      fill=(255, 255, 255), outline=(52, 73, 94), width=3)
        
        # Header line
        header_y = paper_y + 30
        draw.rectangle([paper_x + 20, header_y, paper_x + paper_width - 20, header_y + 25], 
                      fill=(52, 73, 94))
        
        # Text lines
        line_height = 15
        line_spacing = 25
        start_y = header_y + 50
        
        for i in range(8):
            y = start_y + (i * line_spacing)
            if i % 3 == 0:
                # Longer lines for paragraphs
                width = paper_width - 60
            else:
                # Shorter lines
                width = paper_width - 100
            
            draw.rectangle([paper_x + 30, y, paper_x + 30 + width, y + line_height], 
                          fill=(149, 165, 166))
        
        # Search icon in corner
        search_x = paper_x + paper_width - 60
        search_y = paper_y + paper_height - 60
        
        # Magnifying glass circle
        draw.ellipse([search_x, search_y, search_x + 30, search_y + 30], 
                    outline=(231, 76, 60), width=4)
        
        # Magnifying glass handle
        draw.line([search_x + 25, search_y + 25, search_x + 40, search_y + 40], 
                 fill=(231, 76, 60), width=4)
        
        # Save the icon
        img.save('icon.png', 'PNG')
        print("Icon created: icon.png")
        
        # Create .icns file for macOS if possible
        try:
            # Create different sizes for the icon set
            sizes = [16, 32, 128, 256, 512]
            icon_images = []
            
            for icon_size in sizes:
                resized = img.resize((icon_size, icon_size), Image.Resampling.LANCZOS)
                icon_images.append(resized)
            
            # Save as ICO file for cross-platform compatibility
            img.save('icon.ico', format='ICO', sizes=[(s, s) for s in sizes])
            print("Icon created: icon.ico")
            
        except Exception as e:
            print(f"Could not create ICO file: {e}")
    
    if __name__ == "__main__":
        create_app_icon()

except ImportError:
    print("PIL (Pillow) not available. Creating a simple text-based icon placeholder.")
    
    # Create a simple text file as a placeholder
    with open('icon_instructions.txt', 'w') as f:
        f.write("""
Icon Creation Instructions:

To create a proper icon for the application:

1. Install Pillow: pip install Pillow
2. Run: python create_icon.py

Or manually create an icon:
- Create a 512x512 pixel image
- Use a newspaper/document theme
- Save as icon.png and icon.ico
- The icon should represent searching through historical newspapers

For macOS .icns format:
- Use online converters or tools like iconutil
- Or create multiple PNG sizes: 16x16, 32x32, 128x128, 256x256, 512x512
""")
    print("Created icon_instructions.txt - please follow instructions to create an icon.")