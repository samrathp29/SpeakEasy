#!/bin/bash

# SpeakEasy Bootstrap Script
# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}==== SpeakEasy Setup ====${NC}"

# 1. Check for Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 is not installed.${NC}"
    exit 1
fi

# 2. Create Virtual Environment
echo -e "📦 Creating virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# 3. Install Dependencies
echo -e "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# 4. Setup API Keys
if [ ! -f .env ]; then
    echo -e "\n${BLUE}🔑 API Key Configuration${NC}"
    echo "To get keys, visit:"
    echo "- Groq: https://console.groq.com/keys"
    echo "- Gemini: https://aistudio.google.com/app/apikey"
    echo ""
    
    read -p "Enter Groq API Key: " groq_key
    read -p "Enter Gemini API Key: " gemini_key
    
    echo "GROQ_API_KEY=$groq_key" > .env
    echo "GEMINI_API_KEY=$gemini_key" >> .env
    echo -e "${GREEN}✓ .env file created!${NC}"
fi

# 5. Make launcher executable
chmod +x start_speakeasy.command

echo -e "\n${GREEN}✨ Setup Complete!${NC}"
echo -e "You can now start SpeakEasy by double-clicking ${BLUE}start_speakeasy.command${NC} or running ${BLUE}python3 main.py${NC}"
