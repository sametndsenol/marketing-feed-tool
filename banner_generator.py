import os
import requests
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

class FeedBannerGenerator:
    def __init__(self, output_dir="output", font_path="/System/Library/Fonts/Helvetica.ttc", font_size=40):
        self.output_dir = output_dir
        self.font_path = font_path
        self.font_size = font_size
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
    def fetch_feed(self, url):
        """Fetches the XML feed from the given URL or local file path."""
        print(f"Fetching feed from {url}...")
        try:
            if os.path.exists(url):
                with open(url, 'rb') as f:
                    return f.read()
            else:
                response = requests.get(url)
                response.raise_for_status()
                return response.content
        except Exception as e:
            print(f"Error fetching feed: {e}")
            return None

    def parse_feed(self, xml_content):
        """Parses the XML feed and yields product items."""
        print("Parsing feed...")
        try:
            root = ET.fromstring(xml_content)
            
            # Handle RSS feeds (channel/item)
            items = root.findall(".//item")
            if not items:
                # Try finding 'entry' for Atom feeds
                items = root.findall(".//entry")
                
            print(f"Found {len(items)} items.")
            
            products = []
            for item in items:
                # flexible parsing for common field names
                title = item.findtext("title") or item.findtext("{http://base.google.com/ns/1.0}title")
                
                # Try to find price
                price = item.findtext("price") or item.findtext("{http://base.google.com/ns/1.0}price")
                
                # Try to find image
                image_link = item.findtext("image_link") or item.findtext("{http://base.google.com/ns/1.0}image_link") or item.findtext("link")
                
                if title and image_link:
                    products.append({
                        "name": title,
                        "price": price or "Check Price",
                        "image_url": image_link
                    })
            return products
        except Exception as e:
            print(f"Error parsing XML: {e}")
            return []

    def process_image(self, product, banner_color=(255, 0, 0, 200), text_color=(255, 255, 255)):
        """Downloads image and adds a banner."""
        image_url = product["image_url"]
        name = product["name"]
        price = product["price"]
        
        print(f"Processing: {name}")
        
        try:
            # Download image
            img_response = requests.get(image_url)
            img = Image.open(BytesIO(img_response.content))
            img = img.convert("RGB") # Ensure RGB for JPEG saving
            
            # Setup drawing
            width, height = img.size
            draw = ImageDraw.Draw(img)
            
            # Load font
            try:
                font = ImageFont.truetype(self.font_path, self.font_size)
                small_font = ImageFont.truetype(self.font_path, int(self.font_size * 0.7))
            except IOError:
                print("Font not found, using default.")
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()

            # Define banner dimensions (bottom 20% of image)
            banner_height = int(height * 0.2)
            banner_y = height - banner_height
            
            # Draw banner background
            # Using a semi-transparent rectangle requires a separate layer
            overlay = Image.new('RGBA', img.size, (0,0,0,0))
            draw_overlay = ImageDraw.Draw(overlay)
            draw_overlay.rectangle([(0, banner_y), (width, height)], fill=banner_color)
            
            img = img.convert("RGBA")
            img = Image.alpha_composite(img, overlay)
            img = img.convert("RGB")
            draw = ImageDraw.Draw(img)
            
            # Draw Text
            # Position text
            text_x = 20
            text_y = banner_y + 20
            
            draw.text((text_x, text_y), name, font=small_font, fill=text_color)
            draw.text((text_x, text_y + self.font_size), price, font=font, fill=text_color)
            
            # Save
            filename = f"banner_{name[:10].replace(' ', '_')}.jpg"
            # Remove invalid chars
            filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c in ('_', '.')])
            
            output_path = os.path.join(self.output_dir, filename)
            img.save(output_path)
            print(f"Saved to {output_path}")
            
        except Exception as e:
            print(f"Error processing image for {name}: {e}")

if __name__ == "__main__":
    # Example usage
    # Replace this with a real feed URL or input
    feed_url = input("Enter XML Feed URL: ")
    
    if feed_url:
        generator = FeedBannerGenerator()
        xml_content = generator.fetch_feed(feed_url)
        if xml_content:
            products = generator.parse_feed(xml_content)
            # Process first 5 for demo
            for p in products[:5]:
                generator.process_image(p)
