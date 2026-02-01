import os
import requests
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from google.cloud import storage
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CloudFeedBannerGenerator:
    def __init__(self, bucket_name, font_path=None, font_size=40):
        self.bucket_name = bucket_name
        self.font_size = font_size
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)
        
        # In Cloud Run, system fonts might not be available at the same path.
        # We usually package a font file or use default.
        self.font_path = font_path

    def fetch_feed(self, url):
        logger.info(f"Fetching feed from {url}...")
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.content
        except Exception as e:
            logger.error(f"Error fetching feed: {e}")
            return None

    def parse_feed(self, xml_content):
        logger.info("Parsing feed...")
        try:
            root = ET.fromstring(xml_content)
            
            # Handle RSS and Atom
            items = root.findall(".//item")
            if not items:
                items = root.findall(".//entry")
                
            logger.info(f"Found {len(items)} items.")
            
            products = []
            for item in items:
                title = item.findtext("title") or item.findtext("{http://base.google.com/ns/1.0}title")
                price = item.findtext("price") or item.findtext("{http://base.google.com/ns/1.0}price")
                image_link = item.findtext("image_link") or item.findtext("{http://base.google.com/ns/1.0}image_link") or item.findtext("link")
                
                if title and image_link:
                    products.append({
                        "name": title,
                        "price": price or "Check Price",
                        "image_url": image_link
                    })
            return products
        except Exception as e:
            logger.error(f"Error parsing XML: {e}")
            return []

    def process_and_upload(self, product, banner_color=(255, 0, 0, 200), text_color=(255, 255, 255)):
        image_url = product["image_url"]
        name = product["name"]
        price = product["price"]
        
        logger.info(f"Processing: {name}")
        
        try:
            # Download image
            img_response = requests.get(image_url)
            img = Image.open(BytesIO(img_response.content))
            img = img.convert("RGB")
            
            width, height = img.size
            draw = ImageDraw.Draw(img)
            
            # Load Font (Default if path not valid)
            try:
                if self.font_path and os.path.exists(self.font_path):
                    font = ImageFont.truetype(self.font_path, self.font_size)
                    small_font = ImageFont.truetype(self.font_path, int(self.font_size * 0.7))
                else:
                    font = ImageFont.load_default()
                    small_font = ImageFont.load_default()
            except IOError:
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()

            # Create Banner
            banner_height = int(height * 0.2)
            banner_y = height - banner_height
            
            overlay = Image.new('RGBA', img.size, (0,0,0,0))
            draw_overlay = ImageDraw.Draw(overlay)
            draw_overlay.rectangle([(0, banner_y), (width, height)], fill=banner_color)
            
            img = img.convert("RGBA")
            img = Image.alpha_composite(img, overlay)
            img = img.convert("RGB")
            draw = ImageDraw.Draw(img)
            
            # Draw Text
            text_x = 20
            text_y = banner_y + 20
            
            draw.text((text_x, text_y), name, font=small_font, fill=text_color)
            draw.text((text_x, text_y + self.font_size), price, font=font, fill=text_color)
            
            # Save to Buffer (Memory) instead of Disk
            output_buffer = BytesIO()
            img.save(output_buffer, format="JPEG")
            output_buffer.seek(0)
            
            # Upload to GCS
            filename = f"processed/banner_{name[:10].replace(' ', '_')}_{os.urandom(4).hex()}.jpg"
            # Sanitize filename
            filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c in ('_', '.', '/')])
            
            blob = self.bucket.blob(filename)
            blob.upload_from_file(output_buffer, content_type="image/jpeg")
            
            # Make public (optional, depends on use case) or generate signed URL
            # blob.make_public() 
            
            public_url = blob.public_url
            logger.info(f"Uploaded to {public_url}")
            
            return public_url
            
        except Exception as e:
            logger.error(f"Error processing image for {name}: {e}")
            return None
