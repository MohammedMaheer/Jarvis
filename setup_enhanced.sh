#!/bin/bash

echo "🚀 Setting up Enhanced JARVIS with Perplexity AI..."

# Check if virtual environment is active
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Please activate your virtual environment first:"
    echo "source .venv/bin/activate"
    exit 1
fi

# Install additional packages for enhanced features
echo "📦 Installing additional packages..."
pip install opencv-contrib-python

# Create environment file for API keys
echo "🔑 Setting up environment configuration..."
cat > .env << EOF
# Perplexity AI API Key
PERPLEXITY_API_KEY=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

# Optional: OpenAI API Key for additional AI features
# OPENAI_API_KEY=your_openai_api_key_here
EOF

# Create example user profile
echo "👤 Creating example user profile..."
cat > user_profile_example.json << EOF
{
  "name": "User",
  "preferences": {
    "weather_location": "New York",
    "news_categories": ["technology", "science", "ai"],
    "music_genre": "electronic",
    "wake_up_time": "07:00",
    "sleep_time": "23:00",
    "language": "English",
    "temperature_unit": "Celsius"
  },
  "interests": [
    "artificial intelligence",
    "programming",
    "space exploration",
    "renewable energy"
  ],
  "conversation_history": [],
  "learning_data": {},
  "last_updated": "$(date -u +%Y-%m-%dT%H:%M:%S.000Z)"
}
EOF

echo "✅ Enhanced JARVIS setup complete!"
echo ""
echo "🔧 Next steps:"
echo "1. Get your Perplexity API key from: https://www.perplexity.ai/settings/api"
echo "2. Edit .env file and add your API key"
echo "3. Optionally customize user_profile_example.json and rename to user_profile.json"
echo "4. Run: python jarvis.py"
echo ""
echo "🎯 New Enhanced Features:"
echo "• 'Ask [question]' - Use Perplexity AI for intelligent answers"
echo "• 'Search [topic]' - Web search with real-time information"
echo "• 'My name is [name]' - Personalize interactions"
echo "• 'Learn about me [interest]' - Add personal interests"
echo "• 'What do you know about me?' - Review stored information"
echo "• 'Remember that [info]' - Store personal information"
echo "• 'Personalized news' - Get news based on your interests"
echo "• 'Smart weather' - Weather for your preferred location"
echo "• 'AI help [request]' - General AI assistance"
echo "• 'Setup preferences' - Configure personal preferences"
echo ""
echo "🎉 Enjoy your Enhanced JARVIS experience!"
