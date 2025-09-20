#!/usr/bin/env python3
"""
AI Poem Generator - Standalone Version
Generates poems in different styles (Haiku, Sonnet, Free Verse, Limerick).
"""

import os
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser
import threading
import time

# -------------------------
# CONFIGURATION
# -------------------------
# Your Gemini API Key (⚠️ should be kept secret)
API_KEY = "AIzaSyCUK7QX45jh0IjhvwgXCFheSS2CwxPJWPE"

PORT = 5000


class PoemHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_index()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == '/generate':
            self.handle_generate()
        else:
            self.send_error(404)

    def serve_index(self):
        html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><title>AI Poem Generator</title>
<style>
body { font-family: Georgia, serif; background: linear-gradient(135deg,#ffdde1,#ee9ca7); padding: 40px; }
.container { max-width:700px; margin:auto; background:white; padding:25px; border-radius:12px; box-shadow:0 4px 20px rgba(0,0,0,0.15); }
h1 { text-align:center;color:#2c3e50; } label { font-weight:bold; } textarea, select { width:100%; padding:12px; margin:10px 0 20px 0; border:1px solid #ccc; border-radius:8px; font-size:1rem; }
button { background:#8e44ad; color:white; border:none; padding:15px; width:100%; font-size:1.1rem; border-radius:8px; cursor:pointer; }
button:hover { background:#732d91; } .result { margin-top:20px; padding:20px; background:#f6f9fc; border-radius:10px; white-space:pre-wrap; line-height:1.6; font-style:italic; }
</style>
</head>
<body>
<div class="container">
<h1>🎭 AI Poem Generator</h1>
<form id="poemForm">
<label for="style">Choose Poem Style:</label>
<select id="style" name="style" required>
<option value="haiku">Haiku</option>
<option value="sonnet">Sonnet</option>
<option value="freeverse">Free Verse</option>
<option value="limerick">Limerick</option>
</select>
<label for="prompt">Enter Poem Theme:</label>
<textarea id="prompt" rows="4" placeholder="E.g., The beauty of a rainy evening"></textarea>
<button type="submit">Generate Poem</button>
</form>
<div id="result"></div>
</div>

<script>
document.getElementById('poemForm').addEventListener('submit', async function(e){
  e.preventDefault();
  const style = document.getElementById('style').value;
  const prompt = document.getElementById('prompt').value;
  const resultDiv = document.getElementById('result');
  resultDiv.innerHTML = '⏳ Generating your poem...';
  try {
    const response = await fetch('/generate', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ style, prompt })
    });
    const data = await response.json();
    if (data.success) resultDiv.innerHTML = '<div class="result">' + data.content + '</div>';
    else resultDiv.innerHTML = '<div class="result">❌ Error: ' + data.error + '</div>';
  } catch (err) {
    resultDiv.innerHTML = '<div class="result">❌ ' + err.message + '</div>';
  }
});
</script>
</body>
</html>"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())

    def handle_generate(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data.decode('utf-8') or "{}")

        prompt = data.get('prompt', '').strip()
        style = data.get('style', 'freeverse')

        try:
            output = self.generate_poem(prompt, style)
            response = {'success': True, 'content': output}
        except Exception as e:
            response = {'success': False, 'error': str(e)}

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

    def generate_poem(self, prompt, style):
        if not prompt:
            prompt = "a quiet evening"

        style_prompts = {
            "haiku": "Write a haiku (3 lines, 5-7-5 syllable structure) about:",
            "sonnet": "Write a Shakespearean sonnet (14 lines, iambic pentameter) about:",
            "freeverse": "Write a free verse poem (8-12 lines) about:",
            "limerick": "Write a humorous limerick (5 lines, AABBA rhyme) about:"
        }

        if not API_KEY:
            raise RuntimeError("Gemini API key is not set!")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={API_KEY}"
        payload = {
            "contents": [{
                "parts": [{"text": f"{style_prompts.get(style)} {prompt}"}]
            }]
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )

        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                result = json.load(resp)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors='ignore') if hasattr(e, 'read') else ''
            raise RuntimeError(f"HTTP error: {e.code} {e.reason}. Body: {body}")
        except Exception as e:
            raise RuntimeError(f"Request failed: {e}")

        candidates = result.get('candidates', [])
        if candidates and isinstance(candidates, list):
            first = candidates[0]
            text = first.get('content', {}).get('parts', [{}])[0].get('text')
            if text:
                return text

        return "⚠️ Could not generate poem. Try again."


def start_server():
    server = HTTPServer(('localhost', PORT), PoemHandler)
    print(f"🚀 AI Poem Generator running at http://localhost:{PORT}")
    server.serve_forever()


def main():
    if not API_KEY:
        print("❌ Please set your Gemini API key in the file.")
        return

    threading.Thread(target=start_server, daemon=True).start()
    time.sleep(1)
    try:
        webbrowser.open(f"http://localhost:{PORT}")
    except Exception:
        pass

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("👋 Server stopped.")


if __name__ == "__main__":
    main()
