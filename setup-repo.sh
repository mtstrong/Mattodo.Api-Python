#!/bin/bash

# Setup script for Mattodo Python API repository
set -e

echo "=========================================="
echo "Mattodo Python API - Repository Setup"
echo "=========================================="

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "Error: git is not installed"
    exit 1
fi

# Check if gh CLI is installed (optional but helpful)
if command -v gh &> /dev/null; then
    echo "✓ GitHub CLI detected"
    GH_CLI=true
else
    echo "ℹ GitHub CLI not found. You'll need to create the repository manually on GitHub."
    GH_CLI=false
fi

# Initialize git repository
echo ""
echo "Initializing git repository..."
git init

# Create .gitattributes
cat > .gitattributes << 'EOF'
* text=auto eol=lf
*.py text eol=lf
*.md text eol=lf
*.yml text eol=lf
*.yaml text eol=lf
*.json text eol=lf
*.txt text eol=lf
EOF

# Add all files
echo "Adding files to git..."
git add .

# Create initial commit
echo "Creating initial commit..."
git commit -m "Initial commit: Python FastAPI Todo application

- FastAPI framework with async support
- SQLite database with aiosqlite
- Pydantic models with validation
- CRUD operations for todo tasks
- Docker support
- Comprehensive unit tests with pytest
- CI/CD with GitHub Actions"

# Create main branch (if not already on main)
git branch -M main

# Ask for repository creation
echo ""
echo "=========================================="
echo "GitHub Repository Setup"
echo "=========================================="

if [ "$GH_CLI" = true ]; then
    echo "Would you like to create the GitHub repository now? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo "Creating GitHub repository..."
        gh repo create mtstrong/mattodo.api-python \
            --public \
            --source=. \
            --description="A minimal Python FastAPI Todo application" \
            --push
        
        echo ""
        echo "✓ Repository created and code pushed!"
        echo "Repository URL: https://github.com/mtstrong/mattodo.api-python"
    else
        echo "Skipping automatic repository creation."
    fi
else
    echo "Please create a new repository on GitHub:"
    echo "  1. Go to https://github.com/new"
    echo "  2. Repository name: mattodo.api-python"
    echo "  3. Description: A minimal Python FastAPI Todo application"
    echo "  4. Choose visibility (public/private)"
    echo "  5. Do NOT initialize with README, .gitignore, or license"
    echo ""
    echo "After creating the repository, run these commands:"
    echo "  git remote add origin https://github.com/mtstrong/mattodo.api-python.git"
    echo "  git push -u origin main"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Repository is initialized with git"
echo "  2. CI/CD workflow is configured in .github/workflows/ci-cd.yml"
echo "  3. Docker image will be published to ghcr.io/mtstrong/mattodo.api-python"
echo ""
echo "To run locally:"
echo "  pip install -r requirements.txt"
echo "  uvicorn app.main:app --reload"
echo ""
echo "To run tests:"
echo "  pip install -r requirements-dev.txt"
echo "  pytest"
echo ""
