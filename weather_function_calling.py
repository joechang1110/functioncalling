import os
import json
import requests
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# OpenWeatherMap API configuration
WEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
WEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"


def get_current_weather(location, unit="celsius"):
    """
    Get current weather for a specific location using OpenWeatherMap API
    
    Args:
        location (str): City name or city name with country code (e.g., "London,UK")
        unit (str): Temperature unit - "celsius" or "fahrenheit"
    
    Returns:
        dict: Weather information
    """
    try:
        # Map unit to OpenWeatherMap API format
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


# Define the function schema for OpenAI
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
    """
    Chat with OpenAI assistant that can call weather functions
    
    Args:
        user_message (str): The user's message
    
    Returns:
        str: The assistant's response
    """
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
    
    # First API call - let the model decide if it needs to call a function
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=functions,
        tool_choice="auto"
    )
    
    response_message = response.choices[0].message
    
    # Check if the model wants to call a function
    if response_message.tool_calls:
        # Extend conversation with assistant's response
        messages.append(response_message)
        
        # Process each function call
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            print(f"\n🔧 Calling function: {function_name}")
            print(f"📝 Arguments: {function_args}")
            
            # Call the actual function
            if function_name == "get_current_weather":
                function_response = get_current_weather(
                    location=function_args.get("location"),
                    unit=function_args.get("unit", "celsius")
                )
            
            # Add function response to messages
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": function_response
            })
        
        # Second API call - get final response with function results
        second_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        
        return second_response.choices[0].message.content
    
    # No function call needed
    return response_message.content


def main():
    """
    Main function to demonstrate the weather assistant
    """
    print("=" * 60)
    print("Weather Assistant with OpenAI Function Calling")
    print("=" * 60)
    
    # Check for API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("\n❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set it with: export OPENAI_API_KEY='your-key-here'")
        return
    
    if not os.getenv("OPENWEATHER_API_KEY"):
        print("\n❌ Error: OPENWEATHER_API_KEY environment variable not set")
        print("Please set it with: export OPENWEATHER_API_KEY='your-key-here'")
        print("Get your free API key at: https://openweathermap.org/api")
        return
    
    # Example queries
    test_queries = [
        "What's the weather like in London?",
        "How's the weather in Tokyo? Use fahrenheit.",
        "Tell me about the weather in New York and Paris",
        "What should I wear today in San Francisco?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"👤 User: {query}")
        print(f"{'='*60}")
        
        response = chat_with_weather_assistant(query)
        print(f"\n🤖 Assistant: {response}")
        print()


if __name__ == "__main__":
    main()
