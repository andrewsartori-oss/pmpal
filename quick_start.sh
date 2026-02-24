#!/bin/bash

echo "🚀 pmpal Quick Start Setup"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f .env ]; then
    echo ""
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env and add your tokens!"
    echo ""
    echo "You need to add:"
    echo "  1. SLACK_BOT_TOKEN (from Slack OAuth & Permissions)"
    echo "  2. SLACK_APP_TOKEN (from Slack Socket Mode)"
    echo "  3. ANTHROPIC_API_KEY (from https://console.anthropic.com/)"
    echo ""
    echo "Run: nano .env"
    echo "Or: code .env"
    echo "Or: open .env"
    echo ""
else
    echo "✅ .env file already exists"
fi

echo ""
echo "✨ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Follow SETUP_CHECKLIST.md to create your Slack app"
echo "2. Add your tokens to .env"
echo "3. Run: python app.py"
echo ""
echo "Happy building! 🎉"
