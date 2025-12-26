# Weather Assistant with OpenAI Function Calling

A Python project demonstrating OpenAI's function calling feature integrated with the OpenWeatherMap API. Includes both a command-line interface and a Flask web application.

## 🌟 Features

- **OpenAI Function Calling**: Leverages GPT models to intelligently decide when to fetch weather data
- **OpenWeatherMap Integration**: Real-time weather data from anywhere in the world
- **Two Interfaces**:
  - Command-line script for testing and demonstrations
  - Flask web application with a beautiful chat interface
- **Smart Responses**: AI naturally integrates weather data into conversational responses

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key ([Get it here](https://platform.openai.com/api-keys))
- OpenWeatherMap API key ([Get it here](https://openweathermap.org/api))

## 🚀 Installation

1. **Clone or download this project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:

Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

Or export them directly in your terminal:
```bash
export OPENAI_API_KEY='your_openai_api_key_here'
export OPENWEATHER_API_KEY='your_openweather_api_key_here'
```

## 📖 Usage

### Command-Line Interface

Run the standalone script to see function calling in action:

```bash
python weather_function_calling.py
```

This will demonstrate various weather queries and show:
- The user's question
- Function calls being made
- Arguments passed to functions
- Final AI responses with weather data

### Flask Web Application

Start the web server:

```bash
python flask_app.py
```

Then open your browser to:
```
http://localhost:5000
```

You'll see a beautiful chat interface where you can ask weather-related questions naturally!

## 💬 Example Queries

Try asking questions like:

- "What's the weather like in London?"
- "How's the weather in Tokyo? Use fahrenheit."
- "Tell me about the weather in New York and Paris"
- "Should I bring an umbrella today in Seattle?"
- "Is it cold in Moscow right now?"
- "What's the temperature in Singapore in celsius?"

## 🔧 How It Works

### Function Calling Flow

1. **User asks a question** → "What's the weather in Paris?"

2. **OpenAI analyzes the question** → Determines it needs weather data

3. **Function is called** → `get_current_weather(location="Paris", unit="celsius")`

4. **OpenWeatherMap API fetches data** → Returns current weather information

5. **OpenAI receives function result** → Integrates data into natural response

6. **User gets answer** → "The weather in Paris is currently 15°C with clear skies..."

### Code Structure

```
├── weather_function_calling.py  # Standalone CLI demo
├── flask_app.py                 # Flask web application
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

### Key Components

**1. Function Definition** (for OpenAI):
```python
functions = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather in a given location",
            "parameters": { ... }
        }
    }
]
```

**2. Weather API Function**:
```python
def get_current_weather(location, unit="celsius"):
    # Calls OpenWeatherMap API
    # Returns formatted weather data
```

**3. OpenAI Chat Completion**:
```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=functions,
    tool_choice="auto"
)
```

## 🌐 API Endpoints (Flask App)

- `GET /` - Chat interface UI
- `POST /chat` - Process chat messages
  ```json
  Request: {"message": "What's the weather in London?"}
  Response: {"response": "The weather in London is..."}
  ```
- `GET /health` - Health check endpoint

## 📦 Dependencies

- `openai>=1.0.0` - OpenAI API client
- `requests>=2.31.0` - HTTP library for API calls
- `python-dotenv>=1.0.0` - Environment variable management
- `flask>=3.0.0` - Web framework (for Flask app)

## 🎨 Customization

### Add More Functions

You can extend the system with additional weather-related functions:

```python
def get_weather_forecast(location, days=5):
    # Implement 5-day forecast
    pass

def get_air_quality(location):
    # Implement air quality data
    pass
```

Then add them to the `functions` list with proper schemas.

### Change the AI Model

Edit the model parameter in the API calls:
```python
model="gpt-4o"  # Use GPT-4 for better responses
model="gpt-4o-mini"  # Faster and more cost-effective
```

### Customize the System Prompt

Modify the system message to change AI behavior:
```python
{
    "role": "system",
    "content": "You are a friendly weather expert who loves to chat about meteorology..."
}
```

## 🛡️ Error Handling

The code includes error handling for:
- Missing API keys
- Invalid city names
- API request failures
- Network issues

## 💡 Use Cases

- **Weather chatbots** for websites or apps
- **Voice assistants** with weather capabilities
- **Automated weather reports** for specific locations
- **Travel planning tools** with weather integration
- **Smart home systems** with weather-aware automation

## 📝 Notes

- OpenWeatherMap free tier allows 60 calls/minute, 1,000,000 calls/month
- OpenAI API charges based on tokens used
- The function calling feature is available in GPT-4 and GPT-3.5-turbo models

## 🤝 Integration with MySQL (Optional)

Since you mentioned using MySQL, here's how you could extend this:

```python
import mysql.connector

# Store weather queries in database
def log_weather_query(user_id, location, response):
    conn = mysql.connector.connect(
        host="localhost",
        user="your_user",
        password="your_password",
        database="weather_db"
    )
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO weather_logs (user_id, location, response, timestamp) VALUES (%s, %s, %s, NOW())",
        (user_id, location, response)
    )
    conn.commit()
    conn.close()
```

## 🔗 Resources

- [OpenAI Function Calling Documentation](https://platform.openai.com/docs/guides/function-calling)
- [OpenWeatherMap API Documentation](https://openweathermap.org/api)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 📄 License

This project is provided as-is for educational and demonstration purposes.

## 🆘 Troubleshooting

**Problem**: "Missing API keys" error
- **Solution**: Make sure your `.env` file exists and contains both API keys

**Problem**: "Failed to fetch weather data"
- **Solution**: Check if your OpenWeatherMap API key is valid and active (may take a few minutes after creation)

**Problem**: OpenAI rate limit errors
- **Solution**: Wait a moment and try again, or upgrade your OpenAI plan

**Problem**: City not found
- **Solution**: Try using format "CityName,CountryCode" (e.g., "London,UK")

## 🎯 Next Steps

- Add weather forecast (5-day, hourly)
- Implement weather alerts and notifications
- Add more weather data sources
- Create a mobile app interface
- Add user authentication and preferences
- Store conversation history in MySQL
- Add weather visualization (charts, maps)
