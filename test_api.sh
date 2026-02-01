#!/bin/bash
# Simple script to test the API (works for both local and cloud if you change the URL)

# Default to local
URL="http://localhost:8080/process-feed"

echo "Sending test feed to $URL..."
curl -X POST $URL \
     -H "Content-Type: application/json" \
     -d '{"feed_url": "https://raw.githubusercontent.com/sbstjn/xml2json/master/test/data/simple.xml"}'

# Note: Using a public sample XML because localhost file paths won't work easily if we were strictly simulating a remote server,
# but for our local main.py, it actually does support http URLs. 
# The dummy feed I created (test_feed.xml) is local, so we'd need to serve it or use a real URL.
