#!/bin/bash

# Setup script for Mapping Tables Automation Tool
# This script sets up the environment and dependencies

echo "🚀 Setting up Mapping Tables Automation Tool..."

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d" " -f2 | cut -d"." -f1,2)
echo "✓ Python version: $python_version"

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Python packages installed successfully"
else
    echo "❌ Failed to install Python packages"
    exit 1
fi

# Check if Ollama is installed
if command -v ollama &> /dev/null; then
    echo "✓ Ollama is installed"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        echo "✓ Ollama service is running"
    else
        echo "⚠️  Ollama service is not running. Start it with: ollama serve"
    fi
    
    # Check for available models
    models=$(curl -s http://localhost:11434/api/tags | python3 -c "import sys, json; data=json.load(sys.stdin); print([m['name'] for m in data.get('models', [])])" 2>/dev/null)
    if [ "$models" != "[]" ] && [ -n "$models" ]; then
        echo "✓ Available Ollama models: $models"
    else
        echo "⚠️  No Ollama models found. Pull a model with: ollama pull llama3.2"
    fi
    
else
    echo "❌ Ollama is not installed"
    echo "   Please install Ollama from: https://ollama.ai"
    echo "   After installation, run: ollama pull llama3.2"
fi

# Create directories
echo "📁 Creating directories..."
mkdir -p output logs examples

# Generate sample Excel file if pandas is available
if python3 -c "import pandas" 2>/dev/null; then
    echo "📊 Generating sample Excel mapping file..."
    python3 examples/create_sample_mapping.py
else
    echo "⚠️  Pandas not available - skipping sample file generation"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Ensure Ollama is running: ollama serve"
echo "2. Pull an AI model: ollama pull llama3.2"
echo "3. Test the tool: python3 main.py examples/sample_mapping_document.xlsx"
echo ""
echo "For help, run: python3 main.py --help"