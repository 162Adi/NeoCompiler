#!/bin/bash
# Setup script for the mini C++ compiler backend

echo "Setting up Mini C++ Compiler Backend..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Generate training data
echo "Generating training data..."
cd ai_explainer
python data_generator.py
cd ..

echo "Setup complete!"
echo ""
echo "To start the server:"
echo "  source venv/bin/activate"
echo "  python api/server.py"
echo ""
echo "The server will run on http://localhost:5000"

