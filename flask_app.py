from flask import Flask, request, jsonify, render_template_string
import os
import json
import requests
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# OpenWeatherMap API configuration
WEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
WEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"


def get_current_weather(location, unit="celsius"):
    """Get current weather for a specific location"""
    try:
        units = "metric" if unit == "celsius" else "imperial"
        
        params = {
            "q": location,
            "appid": WEATHER_API_KEY,
            "units": units
        }
        
        response = requests.get(WEATHER_BASE_URL, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        weather_info = {
            "location": data["name"],
            "country": data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"],
            "unit": unit
        }
        
        return json.dumps(weather_info)
    
    except requests.exceptions.RequestException as e:
        return json.dumps({"error": f"Failed to fetch weather data: {str(e)}"})


# Define function schema for OpenAI
functions = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather in a given location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city name, e.g. London or London,UK"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "The temperature unit to use"
                    }
                },
                "required": ["location"],
                "additionalProperties": False
            }
        }
    }
]


def chat_with_weather_assistant(user_message):
    """Process user message with OpenAI function calling"""
    messages = [
        {
            "role": "system",
            "content": "You are a helpful weather assistant. When users ask about weather, use the get_current_weather function to provide accurate information."
        },
        {
            "role": "user",
            "content": user_message
        }
    ]
    
    # First API call
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=functions,
        tool_choice="auto"
    )
    
    response_message = response.choices[0].message
    
    # Check if function call is needed
    if response_message.tool_calls:
        messages.append(response_message)
        
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            if function_name == "get_current_weather":
                function_response = get_current_weather(
                    location=function_args.get("location"),
                    unit=function_args.get("unit", "celsius")
                )
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": function_response
            })
        
        # Second API call with function results
        second_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        
        return second_response.choices[0].message.content
    
    return response_message.content


# HTML template for the chat interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Weather Assistant</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            text-align: center;
        }
        .header h1 { margin-bottom: 5px; }
        .header p { opacity: 0.9; font-size: 14px; }
        .chat-box {
            height: 500px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        .message {
            margin-bottom: 15px;
            padding: 12px 16px;
            border-radius: 10px;
            max-width: 80%;
            line-height: 1.5;
        }
        .user-message {
            background: #667eea;
            color: white;
            margin-left: auto;
            text-align: right;
        }
        .assistant-message {
            background: white;
            border: 1px solid #e0e0e0;
        }
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
        }
        #userInput {
            flex: 1;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s;
        }
        #userInput:focus { border-color: #667eea; }
        #sendBtn {
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: bold;
            transition: transform 0.2s;
        }
        #sendBtn:hover { transform: scale(1.05); }
        #sendBtn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        .loading {
            display: none;
            text-align: center;
            padding: 10px;
            color: #666;
        }
        .examples {
            padding: 15px 20px;
            background: #f0f0f0;
            border-top: 1px solid #e0e0e0;
        }
        .examples p {
            font-size: 12px;
            color: #666;
            margin-bottom: 8px;
        }
        .example-btn {
            display: inline-block;
            margin: 3px;
            padding: 6px 12px;
            background: white;
            border: 1px solid #ddd;
            border-radius: 15px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
        }
        .example-btn:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>☀️ Weather Assistant</h1>
            <p>Ask me about weather anywhere in the world!</p>
        </div>
        
        <div class="chat-box" id="chatBox">
            <div class="message assistant-message">
                👋 Hello! I'm your weather assistant. Ask me about the weather in any city!
            </div>
        </div>
        
        <div class="loading" id="loading">⏳ Thinking...</div>
        
        <div class="examples">
            <p><strong>Try asking:</strong></p>
            <span class="example-btn" onclick="sendExample('What\\'s the weather in London?')">London weather</span>
            <span class="example-btn" onclick="sendExample('How\\'s the weather in Tokyo?')">Tokyo weather</span>
            <span class="example-btn" onclick="sendExample('Weather in New York in fahrenheit')">New York (°F)</span>
            <span class="example-btn" onclick="sendExample('Should I bring an umbrella in Paris?')">Paris umbrella?</span>
        </div>
        
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Ask about the weather..." onkeypress="handleKeyPress(event)">
            <button id="sendBtn" onclick="sendMessage()">Send</button>
        </div>
    </div>

    <script>
        function addMessage(content, isUser) {
            const chatBox = document.getElementById('chatBox');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + (isUser ? 'user-message' : 'assistant-message');
            messageDiv.textContent = content;
            chatBox.appendChild(messageDiv);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        async function sendMessage() {
            const input = document.getElementById('userInput');
            const sendBtn = document.getElementById('sendBtn');
            const loading = document.getElementById('loading');
            const message = input.value.trim();
            
            if (!message) return;
            
            addMessage(message, true);
            input.value = '';
            sendBtn.disabled = true;
            loading.style.display = 'block';
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                if (data.error) {
                    addMessage('Error: ' + data.error, false);
                } else {
                    addMessage(data.response, false);
                }
            } catch (error) {
                addMessage('Error: Failed to get response', false);
            } finally {
                loading.style.display = 'none';
                sendBtn.disabled = false;
                input.focus();
            }
        }

        function sendExample(text) {
            document.getElementById('userInput').value = text;
            sendMessage();
        }

        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """Render the chat interface"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({"error": "No message provided"}), 400
        
        # Get response from OpenAI with function calling
        response = chat_with_weather_assistant(user_message)
        
        return jsonify({"response": response})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"})


if __name__ == '__main__':
    # Check for required API keys
    if not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENWEATHER_API_KEY"):
        print("\n❌ Error: Missing API keys!")
        print("Please set OPENAI_API_KEY and OPENWEATHER_API_KEY in your .env file")
        print("See .env.example for reference")
        exit(1)
    
    print("\n" + "="*60)
    print("🌤️  Weather Assistant Flask App")
    print("="*60)
    print("📍 Server: http://localhost:5000")
    print("🔑 Make sure your API keys are configured in .env")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000)
