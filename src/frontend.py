"""Flask frontend for Sauron as a Service."""
import os

import requests
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

API_URL = os.environ.get("API_URL", "http://localhost:8000")

TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sauron as a Service</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
    <style>
        :root {
            --ember-orange: #ff4500;
            --dark-flame: #8b0000;
            --mordor-black: #0a0a0a;
            --shadow-gray: #1a1a1a;
            --ash-gray: #2d2d2d;
        }
        
        body {
            font-family: 'Crimson Text', serif;
            background: radial-gradient(ellipse at center bottom, #1a0a00 0%, var(--mordor-black) 50%, #000 100%);
            min-height: 100vh;
        }
        
        .cinzel { font-family: 'Cinzel', serif; }
        
        .eye-container {
            position: relative;
            width: 120px;
            height: 180px;
        }
        
        .eye-outer {
            position: absolute;
            width: 100%;
            height: 100%;
            border: 3px solid var(--ember-orange);
            border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
            box-shadow: 
                0 0 30px var(--ember-orange),
                0 0 60px var(--dark-flame),
                inset 0 0 30px rgba(255, 69, 0, 0.3);
            animation: pulse 2s ease-in-out infinite;
        }
        
        .eye-slit {
            position: absolute;
            top: 50%;
            left: 50%;
            width: 8px;
            height: 60%;
            background: linear-gradient(to bottom, var(--ember-orange), #ffcc00, var(--ember-orange));
            transform: translate(-50%, -50%);
            border-radius: 50%;
            box-shadow: 0 0 20px var(--ember-orange), 0 0 40px #ff6600;
            animation: slit-pulse 3s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0%, 100% { box-shadow: 0 0 30px var(--ember-orange), 0 0 60px var(--dark-flame), inset 0 0 30px rgba(255, 69, 0, 0.3); }
            50% { box-shadow: 0 0 50px var(--ember-orange), 0 0 100px var(--dark-flame), inset 0 0 50px rgba(255, 69, 0, 0.5); }
        }
        
        @keyframes slit-pulse {
            0%, 100% { width: 8px; }
            50% { width: 12px; }
        }
        
        .message-user {
            background: linear-gradient(135deg, var(--ash-gray) 0%, var(--shadow-gray) 100%);
            border-left: 3px solid #666;
        }
        
        .message-assistant {
            background: linear-gradient(135deg, rgba(139, 0, 0, 0.2) 0%, rgba(255, 69, 0, 0.1) 100%);
            border-left: 3px solid var(--ember-orange);
        }
        
        .chat-input {
            background: var(--shadow-gray);
            border: 1px solid var(--ash-gray);
            transition: all 0.3s ease;
        }
        
        .chat-input:focus {
            border-color: var(--ember-orange);
            box-shadow: 0 0 20px rgba(255, 69, 0, 0.3);
            outline: none;
        }
        
        .send-btn {
            background: linear-gradient(135deg, var(--dark-flame) 0%, var(--ember-orange) 100%);
            transition: all 0.3s ease;
        }
        
        .send-btn:hover {
            box-shadow: 0 0 30px rgba(255, 69, 0, 0.5);
            transform: scale(1.02);
        }
        
        .send-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .loading-ring {
            border: 3px solid var(--ash-gray);
            border-top: 3px solid var(--ember-orange);
            border-radius: 50%;
            width: 24px;
            height: 24px;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .ember-particles {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            overflow: hidden;
            z-index: 0;
        }
        
        .ember {
            position: absolute;
            bottom: -10px;
            width: 4px;
            height: 4px;
            background: var(--ember-orange);
            border-radius: 50%;
            animation: rise 8s ease-in infinite;
            opacity: 0;
        }
        
        @keyframes rise {
            0% { opacity: 0; transform: translateY(0) scale(1); }
            10% { opacity: 0.8; }
            90% { opacity: 0.2; }
            100% { opacity: 0; transform: translateY(-100vh) scale(0.3); }
        }
    </style>
</head>
<body class="text-gray-200">
    <div class="ember-particles" id="embers"></div>
    
    <div class="relative z-10 min-h-screen flex flex-col">
        <!-- Header -->
        <header class="py-8 text-center border-b border-orange-900/30">
            <div class="flex items-center justify-center gap-6">
                <div class="eye-container scale-50">
                    <div class="eye-outer"></div>
                    <div class="eye-slit"></div>
                </div>
                <div>
                    <h1 class="cinzel text-4xl font-black tracking-wider" style="color: var(--ember-orange); text-shadow: 0 0 30px rgba(255, 69, 0, 0.5);">
                        SAURON AS A SERVICE
                    </h1>
                    <p class="text-orange-800 mt-2 text-lg italic">One does not simply ask... but you may try.</p>
                </div>
            </div>
        </header>
        
        <!-- Chat Container -->
        <main class="flex-1 max-w-4xl mx-auto w-full p-6 flex flex-col">
            <div id="chat-messages" class="flex-1 space-y-4 overflow-y-auto mb-6 pr-2" style="max-height: 60vh;">
                <div class="message-assistant p-4 rounded-lg">
                    <p class="text-orange-400 font-semibold cinzel mb-2">The Eye of Sauron</p>
                    <p class="text-gray-300">I see you... What knowledge do you seek from the Dark Lord?</p>
                </div>
            </div>
            
            <!-- Input Area -->
            <div class="mt-auto">
                <div class="flex gap-4">
                    <textarea 
                        id="user-input" 
                        class="chat-input flex-1 p-4 rounded-lg text-gray-200 resize-none text-lg"
                        rows="3"
                        placeholder="Speak, and the Eye shall answer..."
                    ></textarea>
                    <button id="send-btn" class="send-btn px-8 rounded-lg cinzel font-bold text-white">
                        <span id="btn-text">SEND</span>
                        <div id="btn-loading" class="loading-ring hidden"></div>
                    </button>
                </div>
                <p class="text-center text-orange-900 mt-4 text-sm">Powered by the fires of Mount Doom (TinyLlama)</p>
            </div>
        </main>
    </div>
    
    <script>
        // Create ember particles
        const embersContainer = document.getElementById('embers');
        for (let i = 0; i < 20; i++) {
            const ember = document.createElement('div');
            ember.className = 'ember';
            ember.style.left = Math.random() * 100 + '%';
            ember.style.animationDelay = Math.random() * 8 + 's';
            ember.style.animationDuration = (6 + Math.random() * 4) + 's';
            embersContainer.appendChild(ember);
        }
        
        const chatMessages = document.getElementById('chat-messages');
        const userInput = document.getElementById('user-input');
        const sendBtn = document.getElementById('send-btn');
        const btnText = document.getElementById('btn-text');
        const btnLoading = document.getElementById('btn-loading');
        
        let conversationHistory = [];
        
        function addMessage(role, content) {
            const messageDiv = document.createElement('div');
            messageDiv.className = role === 'user' ? 'message-user p-4 rounded-lg' : 'message-assistant p-4 rounded-lg';
            
            const roleLabel = document.createElement('p');
            roleLabel.className = role === 'user' ? 'text-gray-400 font-semibold cinzel mb-2' : 'text-orange-400 font-semibold cinzel mb-2';
            roleLabel.textContent = role === 'user' ? 'You' : 'The Eye of Sauron';
            
            const contentP = document.createElement('p');
            contentP.className = 'text-gray-300';
            contentP.textContent = content;
            
            messageDiv.appendChild(roleLabel);
            messageDiv.appendChild(contentP);
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        async function sendMessage() {
            const content = userInput.value.trim();
            if (!content) return;
            
            userInput.value = '';
            addMessage('user', content);
            conversationHistory.push({role: 'user', content: content});
            
            sendBtn.disabled = true;
            btnText.classList.add('hidden');
            btnLoading.classList.remove('hidden');
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({messages: conversationHistory})
                });
                
                const data = await response.json();
                const assistantContent = data.response;
                
                conversationHistory.push({role: 'assistant', content: assistantContent});
                addMessage('assistant', assistantContent);
            } catch (error) {
                addMessage('assistant', 'The palantír grows dark... An error has occurred.');
            } finally {
                sendBtn.disabled = false;
                btnText.classList.remove('hidden');
                btnLoading.classList.add('hidden');
            }
        }
        
        sendBtn.addEventListener('click', sendMessage);
        userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(TEMPLATE)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    response = requests.post(
        f"{API_URL}/chat",
        json=data,
        timeout=300,
    )
    return jsonify(response.json())


@app.route("/api/health")
def health():
    response = requests.get(f"{API_URL}/health", timeout=10)
    return jsonify(response.json())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)

