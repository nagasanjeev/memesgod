from flask import Flask, render_template_string, request, jsonify
import cv2
import requests
import random
import base64
import numpy as np

app = Flask(__name__)

# Load lightweight face/smile detectors built into OpenCV
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')

# Fetch internet memes into PC memory
all_memes = []
try:
    response = requests.get("https://api.imgflip.com/get_memes", timeout=5).json()
    if response["success"]: 
        all_memes = response["data"]["memes"]
except Exception:
    all_memes = [{"name": "Happy", "url": "https://i.imgflip.com/1bij.jpg"}]

def get_meme_url(expression):
    keywords = ["confused"]
    if expression == "smiling": 
        keywords = ["happy", "doge", "epic"]
    elif expression == "neutral": 
        keywords = ["stare", "npc", "serious"]
    
    matched = [m for m in all_memes if any(k in m["name"].lower() for k in keywords)]
    return random.choice(matched)["url"] if matched else random.choice(all_memes)["url"]

# --- PREMIUM DARK THEME USER INTERFACE WITH SEPARATE SECTIONS ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Memegod - Live Meme Stream</title>
    <style>
        :root {
            --bg-main: #0d1117;
            --bg-card: #161b22;
            --accent: #58a6ff;
            --border: #30363d;
            --text-glow: #79c0ff;
        }
        
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            text-align: center; 
            background: var(--bg-main); 
            color: #c9d1d9; 
            margin: 0; 
            padding: 15px;
        }

        .header-container {
            margin-bottom: 25px;
        }

        .app-name {
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 4px;
            color: var(--accent);
            font-weight: bold;
            margin: 0;
        }

        h1 { 
            margin: 5px 0; 
            font-size: 2.2rem; 
            font-weight: 800; 
            letter-spacing: -1px;
            background: linear-gradient(45deg, #ff7b72, #f2590d, #cca700);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0px 0px 20px rgba(242, 89, 13, 0.2);
        }

        .main-layout { 
            display: flex; 
            flex-direction: row; 
            justify-content: center; 
            align-items: flex-start;
            gap: 25px; 
            max-width: 1100px;
            margin: 0 auto;
        }

        .card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 20px;
            width: 100%;
            max-width: 480px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
            box-sizing: border-box;
        }

        /* Mode Selector Tabs */
        .mode-tabs {
            display: flex;
            background: #0d1117;
            border-radius: 8px;
            padding: 4px;
            margin-bottom: 15px;
            border: 1px solid var(--border);
        }

        .tab-btn {
            flex: 1;
            background: transparent;
            border: none;
            color: #8b949e;
            padding: 8px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.2s ease;
        }

        .tab-btn.active {
            background: var(--bg-card);
            color: var(--accent);
            box-shadow: 0 2px 8px rgba(0,0,0,0.4);
        }

        video, .upload-placeholder { 
            width: 100%; 
            aspect-ratio: 4/3;
            border-radius: 12px; 
            border: 1px solid var(--border);
            background: #000;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            box-sizing: border-box;
        }

        video { transform: scaleX(-1); }

        .upload-placeholder img {
            max-width: 100%;
            max-height: 100%;
            border-radius: 12px;
            object-fit: contain;
        }

        /* Styling for Custom Upload Input */
        .file-input-label {
            background: rgba(88, 166, 255, 0.1);
            border: 1px dashed var(--accent);
            color: var(--accent);
            padding: 12px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            display: inline-block;
            margin-top: 15px;
            transition: all 0.2s;
        }

        .file-input-label:hover {
            background: rgba(88, 166, 255, 0.2);
        }

        .meme-wrapper {
            position: relative;
            width: 100%;
            display: inline-block;
        }

        #meme { 
            width: 100%; 
            border-radius: 12px; 
            border: 1px solid var(--border);
            display: block;
        }

        .download-btn {
            position: absolute;
            top: 15px;
            right: 15px;
            background: rgba(13, 17, 23, 0.85);
            border: 1px solid var(--border);
            border-radius: 50%;
            width: 44px;
            height: 44px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.2s ease;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }

        .download-btn:hover {
            background: var(--accent);
            transform: scale(1.05);
        }

        .download-btn svg {
            fill: #c9d1d9;
            width: 20px;
            height: 20px;
        }

        .download-btn:hover svg {
            fill: #0d1117;
        }

        h2 { 
            margin: 0 0 15px 0; 
            font-size: 1.3rem;
            color: #8b949e;
        }

        .vibe-badge {
            display: inline-block;
            background: rgba(88, 166, 255, 0.15);
            color: var(--text-glow);
            padding: 6px 14px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 1rem;
            margin-top: 15px;
            border: 1px solid rgba(88, 166, 255, 0.3);
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* RESPONSIVE LAYOUT FOR MOBILE PHONES */
        @media (max-width: 768px) {
            .main-layout { 
                flex-direction: column; 
                align-items: center;
                gap: 20px;
            }
            h1 { font-size: 1.8rem; }
            .card { width: 100%; }
        }
    </style>
</head>
<body>

    <div class="header-container">
        <div class="app-name">👑 Memegod</div>
        <h1>MEME GENERATE SESUKONDI</h1>
    </div>

    <div class="main-layout">
        <div class="card">
            <div class="mode-tabs">
                <button id="camTab" class="tab-btn active" onclick="switchMode('camera')">🎥 Camera Feed</button>
                <button id="uploadTab" class="tab-btn" onclick="switchMode('upload')">📁 Upload Photo</button>
            </div>

            <div id="camera-section">
                <video id="video" autoplay playsinline muted></video>
            </div>

            <div id="upload-section" style="display: none;">
                <div class="upload-placeholder">
                    <img id="preview-img" src="" style="display:none;">
                    <div id="upload-text" style="color: #8b949e; padding: 20px;">No Image Selected</div>
                </div>
                <label class="file-input-label">
                    Choose Photo From Gallery
                    <input type="file" id="file-input" accept="image/*" style="display: none;" onchange="handleFileSelect(event)">
                </label>
            </div>

            <div><span id="vibe" class="vibe-badge">Scanning...</span></div>
        </div>
        
        <div class="card">
            <h2>🤣 Generated Meme</h2>
            <div class="meme-wrapper">
                <img id="meme" src="https://i.imgflip.com/1bij.jpg" alt="Meme">
                <div class="download-btn" onclick="downloadMeme()" title="Download Meme">
                    <svg viewBox="0 0 24 24">
                        <path d="M5 20h14v-2H5v2zM19 9h-4V3H9v6H5l7 7 7-7z"/>
                    </svg>
                </div>
            </div>
        </div>
    </div>

    <canvas id="canvas" style="display:none;"></canvas>

    <script>
        const video = document.getElementById('video');
        const canvas = document.getElementById('canvas');
        const context = canvas.getContext('2d');
        const memeImg = document.getElementById('meme');
        const vibeText = document.getElementById('vibe');
        const previewImg = document.getElementById('preview-img');
        const uploadText = document.getElementById('upload-text');

        let currentMode = 'camera';
        let streamActive = null;

        // Start Camera Capture Flow
        function startCamera() {
            navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false })
                .then(stream => { 
                    video.srcObject = stream; 
                    streamActive = stream;
                })
                .catch(err => console.log("Camera inactive or restricted: " + err));
        }

        // Handle switching between separate layout tabs
        function switchMode(mode) {
            currentMode = mode;
            if (mode === 'camera') {
                document.getElementById('camera-section').style.display = 'block';
                document.getElementById('upload-section').style.display = 'none';
                document.getElementById('camTab').classList.add('active');
                document.getElementById('uploadTab').classList.remove('active');
                startCamera();
            } else {
                document.getElementById('camera-section').style.display = 'none';
                document.getElementById('upload-section').style.display = 'block';
                document.getElementById('camTab').classList.remove('active');
                document.getElementById('uploadTab').classList.add('active');
                // Drop camera tracks cleanly to save mobile CPU/battery
                if (streamActive) {
                    streamActive.getTracks().forEach(track => track.stop());
                }
                vibeText.innerText = "Awaiting Image Upload";
            }
        }

        // Automatic interval loop for real-time live camera analysis
        setInterval(() => {
            if (currentMode !== 'camera' || video.videoWidth === 0) return;
            canvas.width = video.videoWidth / 2; 
            canvas.height = video.videoHeight / 2;
            context.drawImage(video, 0, 0, canvas.width, canvas.height);
            sendFrameToServer(canvas.toDataURL('image/jpeg', 0.6));
        }, 700);

        // Process file upload selections from gallery
        function handleFileSelect(event) {
            const file = event.target.files[0];
            if (!file) return;

            const reader = new FileReader();
            reader.onload = function(e) {
                // Display the loaded image into the upload card placeholder
                previewImg.src = e.target.result;
                previewImg.style.display = 'block';
                uploadText.style.display = 'none';
                
                vibeText.innerText = "Analyzing Uploaded File...";
                sendFrameToServer(e.target.result);
            }
            reader.readAsDataURL(file);
        }

        // Communicate image frames cleanly to our running Flask backend
        function sendFrameToServer(base64Data) {
            fetch('/process_frame', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image: base64Data })
            })
            .then(res => res.json())
            .then(data => {
                vibeText.innerText = "Expression: " + data.expression.toUpperCase();
                memeImg.src = data.meme_url;
            })
            .catch(() => {});
        }

        // Trigger safe file downloads across cross-platform mobile environments
        function downloadMeme() {
            const link = document.createElement('a');
            link.href = memeImg.src;
            link.target = '_blank';
            link.download = 'memegod_meme.jpg';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }

        // Boot system default choice on page initialization
        startCamera();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/process_frame', methods=['POST'])
def process_frame():
    try:
        data = request.json['image']
        header, encoded = data.split(",", 1)
        img_data = base64.b64decode(encoded)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        expression = "neutral"
        
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            smiles = smile_cascade.detectMultiScale(roi_gray, 1.7, 22)
            if len(smiles) > 0:
                expression = "smiling"
                
        return jsonify({
            "expression": expression,
            "meme_url": get_meme_url(expression)
        })
    except Exception:
        return jsonify({"expression": "neutral", "meme_url": "https://i.imgflip.com/1bij.jpg"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)