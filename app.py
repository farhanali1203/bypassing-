from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import re
import time
import cloudscraper
from urllib.parse import urlparse, urljoin
from fake_useragent import UserAgent

app = Flask(__name__)
CORS(app)

# ========== CONFIGURATION ==========
VALID_API_KEY = "Farhan"
DEVELOPER = "@FarhanXMods"
VERSION = "1.0.0"

# Stats tracking
request_count = 0
success_count = 0

# Setup
scraper = cloudscraper.create_scraper()
ua = UserAgent()

def verify_key(api_key):
    return api_key == VALID_API_KEY

def get_headers():
    return {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }

def extract_url(html):
    """Extract real URL from HTML"""
    patterns = [
        r'window\.location\.href\s*=\s*["\']([^"\']+)["\']',
        r'location\.href\s*=\s*["\']([^"\']+)["\']',
        r'<meta.*?url=([^"\']+)["\']',
        r'<a[^>]*href=["\']([^"\']+)"[^>]*>Continue',
        r'data-url=["\']([^"\']+)["\']',
        r'var\s+url\s*=\s*["\']([^"\']+)["\']',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            url = match.group(1)
            if url.startswith('//'):
                url = 'https:' + url
            return url
    return None

def bypass_link(url):
    """Real bypass function"""
    try:
        headers = get_headers()
        
        # Follow redirects
        response = scraper.get(url, headers=headers, allow_redirects=True, timeout=15)
        
        if response.url != url:
            return response.url
        
        # Try to extract from HTML
        html = response.text
        extracted = extract_url(html)
        
        if extracted:
            if not extracted.startswith('http'):
                extracted = 'https://' + extracted.lstrip('/')
            return extracted
        
        return None
        
    except Exception as e:
        print(f"Error: {e}")
        return None

@app.route('/api', methods=['GET'])
def api_endpoint():
    global request_count, success_count
    
    # Get parameters
    bypass_url = request.args.get('bypass')
    api_key = request.args.get('key')
    
    start_time = time.time()
    
    # API Key validation
    if not verify_key(api_key):
        return jsonify({
            "success": False,
            "error": "Invalid API key",
            "api_developer": DEVELOPER
        }), 401
    
    if not bypass_url:
        return jsonify({
            "success": False,
            "error": "Missing 'bypass' parameter",
            "api_developer": DEVELOPER
        }), 400
    
    request_count += 1
    
    # REAL bypass
    domain = urlparse(bypass_url).netloc
    bypassed = bypass_link(bypass_url)
    
    processing_time = time.time() - start_time
    
    if bypassed and bypassed != bypass_url:
        success_count += 1
        return jsonify({
            "success": True,
            "original_link": bypass_url,
            "bypassed_link": bypassed,
            "domain": domain,
            "processing_time": f"{processing_time:.2f}s",
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "api_developer": DEVELOPER,
            "version": VERSION
        })
    else:
        return jsonify({
            "success": False,
            "error": "Could not bypass link",
            "domain": domain,
            "api_developer": DEVELOPER
        })

@app.route('/')
def home():
    return jsonify({
        "name": "Real Link Bypass API",
        "version": VERSION,
        "endpoint": "/api?bypass=YOUR_URL&key=Farhan",
        "api_developer": DEVELOPER,
        "note": "This actually bypasses real links, not fake demos!"
    })

if __name__ == '__main__':
    print(f"""
    ╔══════════════════════════════════════════════════╗
    ║         REAL Link Bypass API - {DEVELOPER}         ║
    ╠══════════════════════════════════════════════════╣
    ║  ⚠️  This is REAL - no fake links!                ║
    ║  ✅ Actually bypasses real shorteners             ║
    ║  🔑 API Key: Farhan                               ║
    ╚══════════════════════════════════════════════════╝
    """)
    app.run(debug=True, port=5000)