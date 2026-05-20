#!/bin/bash
# GitHub Toolkit Setup Script
# Automatically sets up the GitHub toolkit with your token

echo "╔════════════════════════════════════════════════════════════╗"
echo "║          GitHub Toolkit Setup                              ║"
echo "╚════════════════════════════════════════════════════════════╝"

# Check if token provided
if [ -z "$1" ]; then
    echo ""
    echo "Usage: ./setup.sh YOUR_GITHUB_TOKEN"
    echo ""
    echo "How to get a GitHub Token:"
    echo "1. Go to https://github.com/settings/tokens"
    echo "2. Click 'Generate new token (classic)'"
    echo "3. Select scopes: 'repo', 'admin:repo_hook'"
    echo "4. Generate and copy the token"
    echo ""
    exit 1
fi

TOKEN=$1

echo ""
echo "🔧 Setting up GitHub Toolkit..."
echo ""

# Install Python dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

# Create .env file
echo ""
echo "🔐 Setting up authentication..."
cat > .env << EOF
GITHUB_TOKEN="$TOKEN"
EOF
chmod 600 .env
echo "✓ Created .env file with token"

# Create directories if needed
mkdir -p reports logs

echo ""
echo "✓ Toolkit setup complete!"
echo ""
echo "Next steps:"
echo "1. Run audit: python scripts/github_audit.py"
echo "2. Check results: cat github_audit_report.json"
echo "3. Run automation: python automation/github_automation.py --help"
echo ""
