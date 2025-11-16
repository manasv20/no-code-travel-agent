#!/bin/bash

# Script to push Travel Agent project to GitHub
# Run this after creating the repository on GitHub

REPO_NAME="no-code-travel-agent"
GITHUB_USER="manasv20"

echo "🚀 Pushing Travel Agent to GitHub..."
echo ""

# Check if remote already exists
if git remote get-url origin &>/dev/null; then
    echo "⚠️  Remote 'origin' already exists. Removing it..."
    git remote remove origin
fi

# Add remote repository
echo "📡 Adding remote repository..."
git remote add origin "git@github.com:${GITHUB_USER}/${REPO_NAME}.git"

# Rename branch to main (if needed)
git branch -M main 2>/dev/null || echo "Already on main branch"

# Push to GitHub
echo "⬆️  Pushing to GitHub..."
git push -u origin main

echo ""
echo "✅ Done! Your repository is now at:"
echo "   https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo ""
echo "📝 Next steps:"
echo "   1. Go to https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo "   2. Add a description: 'AI-powered travel planning agent built with n8n'"
echo "   3. Add topics: n8n, travel-agent, ai, no-code, workflow-automation"

