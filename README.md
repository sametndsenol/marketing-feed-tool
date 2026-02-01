# Marketing Feed Banner Tool

A cloud-ready tool that transforms product feed images into marketing banners with price and product name overlays.

## Features

- Fetches XML product feeds (RSS, Atom, Google Merchant Center format)
- Downloads product images
- Adds customizable banners with product name and price
- Uploads processed images to Google Cloud Storage
- REST API for easy integration

## Quick Start (Local)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the local version (no cloud needed)
python banner_generator.py
```

## Deploy to Google Cloud

### Prerequisites
1. [Google Cloud Account](https://cloud.google.com/)
2. [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) installed

### One-Command Deploy
```bash
./deploy.sh
```

### Manual Deploy
```bash
# Login to Google Cloud
gcloud auth login

# Set your project
gcloud config set project YOUR_PROJECT_ID

# Deploy
gcloud run deploy marketing-feed-service \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars BUCKET_NAME=your-bucket-name
```

## API Usage

### Process a Feed
```bash
curl -X POST https://YOUR-CLOUD-RUN-URL/process-feed \
     -H "Content-Type: application/json" \
     -d '{"feed_url": "https://example.com/product-feed.xml"}'
```

### Response
```json
{
  "status": "success",
  "processed_count": 5,
  "results": [
    {
      "name": "Product Name",
      "original": "https://original-image-url.jpg",
      "processed": "https://storage.googleapis.com/bucket/processed/banner_xxx.jpg"
    }
  ]
}
```

## Project Structure

```
MarketingFeedTool/
├── main.py              # Flask web server (Cloud Run entry point)
├── cloud_generator.py   # Cloud-enabled banner generator
├── banner_generator.py  # Local/standalone banner generator
├── Dockerfile           # Container configuration
├── requirements.txt     # Python dependencies
├── deploy.sh           # One-click deploy script
└── test_feed.xml       # Sample feed for testing
```

## Customization

Edit `cloud_generator.py` to customize:
- `banner_color`: RGBA tuple (default: red with transparency)
- `text_color`: RGB tuple (default: white)
- `font_size`: Banner text size

## License

MIT
