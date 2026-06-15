from flask import Flask, render_template_string, request, jsonify
from phishing_detector import PhishingDetector

app = Flask(__name__)
detector = PhishingDetector()

# Minimal HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Phishing Detector</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #121212; color: #ffffff; }
        .container { max-width: 600px; margin: 0 auto; padding: 40px 20px; }
        h1 { text-align: center; margin-bottom: 30px; color: #ffffff; }
        .form-group { margin-bottom: 20px; }
        textarea { width: 100%; padding: 12px; border: 1px solid #333; border-radius: 4px; font-family: monospace; resize: vertical; background: #1e1e1e; color: #ffffff; }
        button { width: 100%; padding: 12px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
        button:hover { background: #1e7e34; }
        .result { margin-top: 30px; padding: 20px; border-radius: 4px; display: none; background: #1e1e1e; border: 1px solid #333; }
        .result.show { display: block; }
        .phishing { background: #2d1b1b; border-left: 4px solid #dc3545; }
        .legitimate { background: #1b2d1b; border-left: 4px solid #28a745; }
        .result-item { margin: 10px 0; font-size: 14px; }
        .label { font-weight: bold; color: #cccccc; }
        .value { margin-left: 5px; color: #ffffff; }
        .confidence { font-size: 18px; font-weight: bold; }
        .risk-high { color: #dc3545; }
        .risk-medium { color: #ff9800; }
        .risk-low { color: #28a745; }
        .spinner { display: none; text-align: center; color: #ffffff; }
        .spinner.show { display: block; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🛡️ Phishing Detector</h1>
        <form id="analyzForm">
            <div class="form-group">
                <textarea id="text" placeholder="Paste email, message, or URL..." rows="6" required></textarea>
            </div>
            <button type="submit">🔍 Analyze</button>
        </form>
        <div class="spinner" id="spinner">Analyzing...</div>
        <div class="result" id="result"></div>
    </div>

    <script>
        document.getElementById('analyzForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const text = document.getElementById('text').value;
            const spinner = document.getElementById('spinner');
            const result = document.getElementById('result');
            
            spinner.classList.add('show');
            result.classList.remove('show');
            
            try {
                const res = await fetch('/analyze', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text })
                });
                const data = await res.json();
                
                const riskClass = 'risk-' + data.risk_level.toLowerCase();
                const resultClass = data.is_phishing ? 'phishing' : 'legitimate';
                const status = data.is_phishing ? '⚠️ PHISHING' : '✅ LEGITIMATE';
                
                result.innerHTML = `
                    <div class="result-item"><span class="label">Status:</span><span class="value">${status}</span></div>
                    <div class="result-item"><span class="label">Confidence:</span><span class="value confidence">${data.confidence}%</span></div>
                    <div class="result-item"><span class="label">Risk Level:</span><span class="value ${riskClass}">${data.risk_level}</span></div>
                    <div class="result-item"><span class="label">Analysis:</span><span class="value">${data.explanation}</span></div>
                `;
                result.className = 'result show ' + resultClass;
            } catch (err) {
                result.innerHTML = '<div style="color: red;">Error analyzing text</div>';
                result.classList.add('show');
            }
            spinner.classList.remove('show');
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    text = data.get('text', '')
    result = detector.predict(text)
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

