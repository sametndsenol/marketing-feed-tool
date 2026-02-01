import os
from flask import Flask, request, jsonify
from cloud_generator import CloudFeedBannerGenerator

app = Flask(__name__)

# Environment variables
BUCKET_NAME = os.environ.get("BUCKET_NAME", "your-bucket-name")

@app.route("/", methods=["GET"])
def health_check():
    return "Service is running", 200

@app.route("/process-feed", methods=["POST"])
def process_feed():
    """
    Expects JSON: { "feed_url": "http://example.com/feed.xml" }
    """
    data = request.get_json()
    if not data or "feed_url" not in data:
        return jsonify({"error": "Missing feed_url"}), 400
    
    feed_url = data["feed_url"]
    
    # Initialize Generator
    # We assume the cloud environment handles auth via Service Account
    try:
        generator = CloudFeedBannerGenerator(bucket_name=BUCKET_NAME)
        
        xml_content = generator.fetch_feed(feed_url)
        if not xml_content:
            return jsonify({"error": "Failed to fetch feed"}), 500
            
        products = generator.parse_feed(xml_content)
        
        results = []
        # Limit processing for demo/performance (e.g. max 10 items)
        # In production, this might trigger a background job instead of waiting
        for p in products[:10]: 
            url = generator.process_and_upload(p)
            if url:
                results.append({"name": p["name"], "original": p["image_url"], "processed": url})
                
        return jsonify({
            "status": "success",
            "processed_count": len(results),
            "results": results
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
