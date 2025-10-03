#!/usr/bin/env python3
"""
RCIP Recipe Viewer

A comprehensive web-based viewer for recipes stored in RCIP (Recipe Collection
Interchange Protocol) format. Provides an intuitive interface for browsing,
searching, and managing recipe collections.

Features:
- Recipe gallery with thumbnails and metadata
- Advanced search and filtering capabilities
- Recipe detail view with full instructions
- Ingredient and allergen information display
- Nutritional information visualization
- Recipe upload and management
- Responsive design for all devices
- Multi-language support

Web Interface:
- Flask-based web application
- RESTful API endpoints
- File upload support
- Real-time search
- Recipe validation

Author: RCIP Viewer System
Version: 1.0.0
License: MIT

Usage:
    python rcip_viewer.py
    Open: http://localhost:5000

Dependencies:
- flask: Web framework
- werkzeug: WSGI utilities
- pathlib: File system operations

Environment:
- RECIPES_DIR: Directory containing .rcip files
- UPLOAD_FOLDER: Directory for new recipe uploads
- ALLOWED_EXTENSIONS: Supported file types (.rcip)
"""

import json
import os
from pathlib import Path
from flask import Flask, render_template_string, send_from_directory, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # For flash messages

# Recipes folder - pointing to parent output folder
RECIPES_DIR = Path("../output")

# File upload settings
UPLOAD_FOLDER = RECIPES_DIR
ALLOWED_EXTENSIONS = {'rcip'}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.

    Args:
        filename (str): The name of the file to check

    Returns:
        bool: True if the file extension is in ALLOWED_EXTENSIONS, False otherwise

    Example:
        >>> allowed_file("recipe.rcip")
        True
        >>> allowed_file("recipe.txt")
        False
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_rcip_file(filepath):
    """
    Validate that a file is a properly formatted RCIP recipe file.

    Args:
        filepath (Path): Path to the file to validate

    Returns:
        tuple: (is_valid: bool, message: str)
            - is_valid: True if file is valid RCIP format, False otherwise
            - message: Description of validation result or error

    Raises:
        FileNotFoundError: If the file doesn't exist
        PermissionError: If the file cannot be read

    Example:
        >>> validate_rcip_file(Path("recipe.rcip"))
        (True, "File is valid")
        >>> validate_rcip_file(Path("invalid.json"))
        (False, "Missing required field: rcip_version")
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Check required RCIP format fields
        required_fields = ['rcip_version', 'meta', 'ingredients', 'steps']
        for field in required_fields:
            if field not in data:
                return False, f"Missing required field: {field}"

        return True, "File is valid"
    except json.JSONDecodeError:
        return False, "Invalid JSON format"
    except Exception as e:
        return False, f"File reading error: {str(e)}"

# ============================================================================
# HTML TEMPLATES
# ============================================================================


# Main page - recipe list
INDEX_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RCIP Recipe Viewer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary: #4ECDC4;
            --secondary: #45B7D1;
            --danger: #FF6B6B;
            --warning: #FFE66D;
            --success: #95E1D3;
            --dark: #2C3E50;
            --light: #7F8C8D;
            --bg: #F7F9FC;
            --card-bg: #FFFFFF;
        }
        
        body {
            font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
            background: var(--bg);
            color: var(--dark);
            line-height: 1.6;
        }
        
        .header {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
            padding: 2rem;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }
        
        .header p {
            opacity: 0.9;
        }
        
        .container {
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }
        
        .stats {
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
            flex-wrap: wrap;
        }
        
        .stat-card {
            flex: 1;
            min-width: 200px;
            background: var(--card-bg);
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .stat-number {
            font-size: 2.5rem;
            font-weight: bold;
            color: var(--primary);
        }
        
        .stat-label {
            color: var(--light);
            margin-top: 0.5rem;
        }
        
        .search-box {
            margin-bottom: 2rem;
        }
        
        .search-input {
            width: 100%;
            padding: 1rem;
            font-size: 1rem;
            border: 2px solid #E0E6ED;
            border-radius: 8px;
            transition: border-color 0.3s;
        }
        
        .search-input:focus {
            outline: none;
            border-color: var(--primary);
        }
        
        .recipes-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 1.5rem;
        }
        
        .recipe-card {
            background: var(--card-bg);
            border-radius: 8px;
            padding: 1.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: all 0.3s;
            cursor: pointer;
            text-decoration: none;
            color: inherit;
            display: block;
        }
        
        .recipe-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 16px rgba(0,0,0,0.15);
        }
        
        .recipe-title {
            font-size: 1.5rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            color: var(--dark);
        }
        
        .recipe-description {
            color: var(--light);
            margin-bottom: 1rem;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }
        
        .recipe-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        
        .badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 1rem;
            font-size: 0.875rem;
            font-weight: 500;
        }
        
        .badge-time {
            background: rgba(78, 205, 196, 0.1);
            color: var(--primary);
        }
        
        .badge-servings {
            background: rgba(69, 183, 209, 0.1);
            color: var(--secondary);
        }
        
        .badge-difficulty {
            background: rgba(255, 230, 109, 0.2);
            color: #d4a000;
        }
        
        .allergens {
            display: flex;
            flex-wrap: wrap;
            gap: 0.25rem;
        }
        
        .allergen-badge {
            background: var(--danger);
            color: white;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        
        .no-recipes {
            text-align: center;
            padding: 3rem;
            color: var(--light);
        }
        
        .footer {
            text-align: center;
            padding: 2rem;
            color: var(--light);
            margin-top: 3rem;
        }
        
        .upload-section {
            background: var(--card-bg);
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
        }
        
        .upload-section h3 {
            margin-bottom: 1rem;
            color: var(--dark);
        }
        
        .upload-container {
            display: flex;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
        }
        
        .file-input {
            display: none;
        }
        
        .file-label {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.75rem 1rem;
            background: var(--bg);
            border: 2px dashed var(--primary);
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s;
            flex: 1;
            min-width: 200px;
        }
        
        .file-label:hover {
            background: rgba(78, 205, 196, 0.1);
            border-color: var(--secondary);
        }
        
        .file-icon {
            font-size: 1.2rem;
        }
        
        .file-text {
            color: var(--dark);
            font-weight: 500;
        }
        
        .upload-button {
            background: var(--primary);
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            transition: background 0.3s;
        }
        
        .upload-button:hover {
            background: var(--secondary);
        }
        
        .flash-messages {
            margin-top: 1rem;
        }
        
        .flash-message {
            padding: 0.75rem 1rem;
            border-radius: 4px;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }
        
        .flash-message:last-child {
            margin-bottom: 0;
        }
        
        .flash-message {
            background: rgba(149, 225, 211, 0.2);
            color: #059669;
            border: 1px solid #10b981;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🍳 RCIP Recipe Viewer</h1>
        <p>View recipes in RCIP format v0.1</p>
    </div>
    
    <div class="container">
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ stats.total }}</div>
                <div class="stat-label">Total Recipes</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.ingredients }}</div>
                <div class="stat-label">Ingredients</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.steps }}</div>
                <div class="stat-label">Cooking Steps</div>
            </div>
        </div>
        
        <div class="search-box">
            <input type="text" 
                   class="search-input" 
                   placeholder="🔍 Search recipes..."
                   id="searchInput"
                   onkeyup="filterRecipes()">
        </div>
        
        <div class="upload-section">
            <h3>📁 Upload Recipe</h3>
            <form action="/upload" method="post" enctype="multipart/form-data" class="upload-form">
                <div class="upload-container">
                    <input type="file" name="file" accept=".rcip" class="file-input" id="fileInput" required>
                    <label for="fileInput" class="file-label">
                        <span class="file-icon">📄</span>
                        <span class="file-text">Choose .rcip file</span>
                    </label>
                    <button type="submit" class="upload-button">⬆️ Upload</button>
                </div>
            </form>
            {% with messages = get_flashed_messages() %}
                {% if messages %}
                    <div class="flash-messages">
                        {% for message in messages %}
                            <div class="flash-message">{{ message }}</div>
                        {% endfor %}
                    </div>
                {% endif %}
            {% endwith %}
        </div>
        
        <div class="recipes-grid" id="recipesGrid">
            {% if recipes %}
                {% for recipe in recipes %}
                <a href="/recipe/{{ recipe.filename }}" class="recipe-card" data-name="{{ recipe.meta.name.lower() }}">
                    <div class="recipe-title">{{ recipe.meta.name }}</div>
                    <div class="recipe-description">
                        {{ recipe.meta.description or 'No description available' }}
                    </div>
                    
                    <div class="recipe-meta">
                        {% if recipe.meta.total_time_minutes %}
                        <span class="badge badge-time">⏱️ {{ recipe.meta.total_time_minutes }} min</span>
                        {% endif %}
                        
                        {% if recipe.meta.servings %}
                        <span class="badge badge-servings">👥 {{ recipe.meta.servings.amount }} servings</span>
                        {% endif %}
                        
                        {% if recipe.meta.difficulty %}
                        <span class="badge badge-difficulty">📊 {{ recipe.meta.difficulty }}</span>
                        {% endif %}
                    </div>
                    
                    {% if recipe.allergens %}
                    <div class="allergens">
                        {% for allergen in recipe.allergens[:5] %}
                        <span class="allergen-badge">{{ allergen }}</span>
                        {% endfor %}
                        {% if recipe.allergens|length > 5 %}
                        <span class="allergen-badge">+{{ recipe.allergens|length - 5 }}</span>
                        {% endif %}
                    </div>
                    {% endif %}
                </a>
                {% endfor %}
            {% else %}
                <div class="no-recipes">
                    <h2>No recipes yet 😢</h2>
                    <p>Run rcip_agent.py to add recipes!</p>
                </div>
            {% endif %}
        </div>
    </div>
    
    <div class="footer">
        <p>Powered by RCIP Format v0.1 | Created with ❤️</p>
    </div>
    
    <script>
        function filterRecipes() {
            const input = document.getElementById('searchInput');
            const filter = input.value.toLowerCase();
            const cards = document.querySelectorAll('.recipe-card');
            
            cards.forEach(card => {
                const name = card.getAttribute('data-name');
                if (name.includes(filter)) {
                    card.style.display = '';
                } else {
                    card.style.display = 'none';
                }
            });
        }
    </script>
</body>
</html>
"""

# Recipe detail page
RECIPE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ recipe.meta.name }} - RCIP Viewer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary: #4ECDC4;
            --secondary: #45B7D1;
            --danger: #FF6B6B;
            --warning: #FFE66D;
            --success: #95E1D3;
            --dark: #2C3E50;
            --light: #7F8C8D;
            --bg: #F7F9FC;
            --card-bg: #FFFFFF;
        }
        
        body {
            font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
            background: var(--bg);
            color: var(--dark);
            line-height: 1.6;
        }
        
        .header {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
            padding: 1rem 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .back-button {
            color: white;
            text-decoration: none;
            padding: 0.5rem 1rem;
            background: rgba(255,255,255,0.2);
            border-radius: 4px;
            transition: background 0.3s;
        }
        
        .back-button:hover {
            background: rgba(255,255,255,0.3);
        }
        
        .container {
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }
        
        .recipe-header {
            background: var(--card-bg);
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
        }
        
        .recipe-title {
            font-size: 2.5rem;
            margin-bottom: 1rem;
            color: var(--dark);
        }
        
        .recipe-description {
            color: var(--light);
            font-size: 1.1rem;
            margin-bottom: 1.5rem;
        }
        
        .recipe-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 1.5rem;
            color: var(--light);
        }
        
        .meta-item {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .allergen-warning {
            background: linear-gradient(135deg, #fed7aa, #fbbf24);
            border: 2px solid #f59e0b;
            padding: 1rem 2rem;
            margin-bottom: 2rem;
            border-radius: 8px;
            display: flex;
            align-items: center;
            gap: 1rem;
            color: #92400e;
            font-weight: 600;
        }
        
        .warning-icon {
            background: #f59e0b;
            color: white;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 900;
            flex-shrink: 0;
        }
        
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
        }
        
        @media (max-width: 768px) {
            .grid {
                grid-template-columns: 1fr;
            }
        }
        
        .card {
            background: var(--card-bg);
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .card-title {
            font-size: 1.5rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            color: var(--dark);
        }
        
        .ingredient-item {
            display: flex;
            align-items: start;
            padding: 0.75rem 0;
            border-bottom: 1px solid #E0E6ED;
        }
        
        .ingredient-item:last-child {
            border-bottom: none;
        }
        
        .ingredient-checkbox {
            margin-right: 1rem;
            margin-top: 0.25rem;
        }
        
        .ingredient-details {
            flex: 1;
        }
        
        .ingredient-name {
            font-weight: 500;
            color: var(--dark);
        }
        
        .ingredient-amount {
            color: var(--primary);
            font-weight: 600;
            margin-right: 0.5rem;
        }
        
        .allergen-badge {
            display: inline-block;
            background: var(--danger);
            color: white;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 0.25rem;
            margin-top: 0.25rem;
        }
        
        .step-item {
            display: flex;
            padding: 1rem 0;
            border-left: 3px solid #E0E6ED;
            padding-left: 1rem;
            margin-bottom: 1rem;
        }
        
        .step-number {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: var(--primary);
            color: white;
            font-weight: 700;
            margin-right: 1rem;
            flex-shrink: 0;
        }
        
        .step-content {
            flex: 1;
        }
        
        .step-text {
            color: var(--dark);
            margin-bottom: 0.5rem;
        }
        
        .step-params {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        
        .param-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.25rem;
            background: var(--bg);
            padding: 0.25rem 0.75rem;
            border-radius: 1rem;
            font-size: 0.875rem;
            color: var(--dark);
        }
        
        .json-section {
            margin-top: 2rem;
        }
        
        .json-viewer {
            background: #2C3E50;
            color: #ECF0F1;
            padding: 1.5rem;
            border-radius: 8px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.875rem;
        }
        
        .print-button {
            background: var(--primary);
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 4px;
            cursor: pointer;
            font-size: 1rem;
            margin-top: 1rem;
        }
        
        .print-button:hover {
            background: var(--secondary);
        }
        
        @media print {
            .header, .back-button, .print-button, .json-section {
                display: none;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-content">
            <a href="/" class="back-button">← Back to list</a>
            <span>RCIP v{{ recipe.rcip_version }}</span>
        </div>
    </div>
    
    <div class="container">
        {% if allergens %}
        <div class="allergen-warning">
            <span class="warning-icon">!</span>
            <div>
                <strong>WARNING: Contains allergens!</strong>
                {% for allergen in allergens %}
                <span class="allergen-badge">{{ allergen }}</span>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        
        <div class="recipe-header">
            <h1 class="recipe-title">{{ recipe.meta.name }}</h1>
            <p class="recipe-description">{{ recipe.meta.description or '' }}</p>
            
            <div class="recipe-meta">
                {% if recipe.meta.total_time_minutes %}
                <div class="meta-item">⏱️ <strong>{{ recipe.meta.total_time_minutes }}</strong> minutes</div>
                {% endif %}
                
                {% if recipe.meta.servings %}
                <div class="meta-item">👥 <strong>{{ recipe.meta.servings.amount }}</strong> {{ recipe.meta.servings.unit }}</div>
                {% endif %}
                
                {% if recipe.meta.difficulty %}
                <div class="meta-item">📊 <strong>{{ recipe.meta.difficulty }}</strong></div>
                {% endif %}
                
                <div class="meta-item">👨‍🍳 {{ recipe.meta.author }}</div>
            </div>
        </div>
        
        <div class="grid">
            <div class="card">
                <h2 class="card-title">🥘 Ingredients</h2>
                {% for ing in recipe.ingredients %}
                <div class="ingredient-item">
                    <input type="checkbox" class="ingredient-checkbox">
                    <div class="ingredient-details">
                        <div>
                            <span class="ingredient-amount">{{ ing.human_amount }}</span>
                            <span class="ingredient-name">{{ ing.name }}</span>
                        </div>
                        {% if ing.allergens %}
                        <div>
                            {% for allergen in ing.allergens %}
                            <span class="allergen-badge">{{ allergen }}</span>
                            {% endfor %}
                        </div>
                        {% endif %}
                        {% if ing.notes %}
                        <div style="color: var(--light); font-size: 0.875rem; margin-top: 0.25rem;">
                            {{ ing.notes }}
                        </div>
                        {% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
            
            <div class="card">
                <h2 class="card-title">📝 Instructions</h2>
                {% for step in recipe.steps %}
                <div class="step-item">
                    <div class="step-number">{{ loop.index }}</div>
                    <div class="step-content">
                        <div class="step-text">{{ step.human_text }}</div>
                        {% if step.params %}
                        <div class="step-params">
                            {% if step.params.time_minutes %}
                            <span class="param-badge">⏱️ {{ step.params.time_minutes }} min</span>
                            {% endif %}
                            {% if step.params.temperature_c %}
                            <span class="param-badge">🌡️ {{ step.params.temperature_c }}°C</span>
                            {% endif %}
                        </div>
                        {% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        
        {% if recipe.extensions and recipe.extensions.source_url %}
        <div class="card" style="margin-top: 2rem;">
            <strong>Source:</strong> <a href="{{ recipe.extensions.source_url }}" target="_blank">{{ recipe.extensions.source_url }}</a>
        </div>
        {% endif %}
        
        <button class="print-button" onclick="window.print()">🖨️ Print Recipe</button>
        
        <div class="json-section">
            <div class="card">
                <h2 class="card-title">{ } JSON (RCIP Format)</h2>
                <div class="json-viewer">
                    <pre>{{ recipe_json }}</pre>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""


# ============================================================================
# FLASK APPLICATION
# ============================================================================

def load_recipes():
    """
    Load all RCIP recipe files from the recipes directory.

    Scans the RECIPES_DIR for .rcip files and loads them into memory.
    Each recipe is processed to extract metadata and allergen information.

    Returns:
        list: List of recipe dictionaries, each containing:
            - filename (str): Name of the recipe file
            - data (dict): Complete recipe JSON data
            - meta (dict): Recipe metadata (name, description, etc.)
            - allergens (list): Sorted list of allergens found in ingredients

    Note:
        Invalid or corrupted files are skipped with error messages printed to console.
        If RECIPES_DIR doesn't exist, returns empty list.

    Example:
        >>> recipes = load_recipes()
        >>> print(f"Loaded {len(recipes)} recipes")
        Loaded 10 recipes
    """
    recipes = []

    if not RECIPES_DIR.exists():
        return recipes

    for file in RECIPES_DIR.glob("*.rcip"):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                recipe_data = json.load(f)

                # Collect all allergens
                allergens = set()
                for ing in recipe_data.get('ingredients', []):
                    allergens.update(ing.get('allergens', []))

                recipes.append({
                    'filename': file.name,
                    'data': recipe_data,
                    'meta': recipe_data.get('meta', {}),
                    'allergens': sorted(list(allergens))
                })
        except Exception as e:
            print(f"❌ Error loading {file.name}: {e}")

    return recipes


def calculate_stats(recipes):
    """
    Calculate statistics for the loaded recipes.

    Args:
        recipes (list): List of recipe dictionaries from load_recipes()

    Returns:
        dict: Statistics containing:
            - total (int): Total number of recipes
            - ingredients (int): Total number of ingredients across all recipes
            - steps (int): Total number of cooking steps across all recipes

    Example:
        >>> recipes = load_recipes()
        >>> stats = calculate_stats(recipes)
        >>> print(f"Total recipes: {stats['total']}")
        Total recipes: 10
    """
    total_ingredients = 0
    total_steps = 0

    for recipe in recipes:
        data = recipe['data']
        total_ingredients += len(data.get('ingredients', []))
        total_steps += len(data.get('steps', []))

    return {
        'total': len(recipes),
        'ingredients': total_ingredients,
        'steps': total_steps
    }


@app.route('/')
def index():
    """
    Main page route - displays the recipe list with statistics and upload form.

    Loads all recipes from the recipes directory and displays them in a grid layout.
    Also shows statistics (total recipes, ingredients, steps) and provides
    a file upload form for adding new recipes.

    Returns:
        str: Rendered HTML template with:
            - recipes: List of recipe data for display
            - stats: Statistics dictionary for the stats cards

    Template Variables:
        recipes (list): Recipe data for template rendering
        stats (dict): Statistics for the stats cards
    """
    recipes = load_recipes()
    stats = calculate_stats(recipes)

    return render_template_string(
        INDEX_TEMPLATE,
        recipes=recipes,
        stats=stats
    )


@app.route('/recipe/<filename>')
def view_recipe(filename):
    """
    Recipe detail page route - displays a single recipe with full details.

    Args:
        filename (str): Name of the recipe file to display

    Returns:
        str: Rendered HTML template with recipe details, or error message

    Template Variables:
        recipe (dict): Complete recipe JSON data
        allergens (list): Sorted list of allergens found in the recipe
        recipe_json (str): Formatted JSON string for display

    HTTP Status Codes:
        200: Recipe displayed successfully
        404: Recipe file not found
        500: Error loading or parsing recipe file
    """
    filepath = RECIPES_DIR / filename

    if not filepath.exists():
        return "Recipe not found", 404

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            recipe = json.load(f)

        # Collect allergens
        allergens = set()
        for ing in recipe.get('ingredients', []):
            allergens.update(ing.get('allergens', []))

        # Format JSON for display
        recipe_json = json.dumps(recipe, ensure_ascii=False, indent=2)

        return render_template_string(
            RECIPE_TEMPLATE,
            recipe=recipe,
            allergens=sorted(list(allergens)),
            recipe_json=recipe_json
        )

    except Exception as e:
        return f"Error loading recipe: {e}", 500


@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Handle file upload for new RCIP recipe files.

    Processes uploaded .rcip files, validates them, and saves them to the recipes directory.
    If a file with the same name exists, a timestamp is added to avoid conflicts.
    Invalid files are rejected and removed.

    Returns:
        redirect: Redirects to the main page with flash message

    Flash Messages:
        Success: "✅ Recipe 'filename' uploaded successfully!"
        Error: Various error messages for different failure scenarios

    Validation:
        - Only .rcip files are accepted
        - Files must be valid JSON
        - Files must contain required RCIP fields (rcip_version, meta, ingredients, steps)

    File Handling:
        - Creates upload directory if it doesn't exist
        - Uses secure_filename() to prevent path traversal attacks
        - Adds timestamp to duplicate filenames
        - Removes invalid files after validation failure
    """
    if 'file' not in request.files:
        flash('❌ No file selected')
        return redirect(url_for('index'))

    file = request.files['file']

    if file.filename == '':
        flash('❌ No file selected')
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        # Create folder if it doesn't exist
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

        # Safe filename
        filename = secure_filename(file.filename)

        # If file with same name exists, add timestamp
        filepath = UPLOAD_FOLDER / filename
        if filepath.exists():
            name, ext = filename.rsplit('.', 1)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.{ext}"
            filepath = UPLOAD_FOLDER / filename

        # Save file
        file.save(filepath)

        # Validate file
        is_valid, message = validate_rcip_file(filepath)

        if is_valid:
            flash(f'✅ Recipe "{filename}" uploaded successfully!')
        else:
            # Remove invalid file
            filepath.unlink()
            flash(f'❌ Validation error: {message}')
    else:
        flash('❌ Only .rcip files are allowed')

    return redirect(url_for('index'))


@app.route('/static/<path:filename>')
def static_files(filename):
    """
    Serve static files (CSS, JS, images) if needed.

    Args:
        filename (str): Name of the static file to serve

    Returns:
        File: The requested static file

    Note:
        Currently not used as all styles are embedded in templates,
        but available for future static file needs.
    """
    return send_from_directory('static', filename)


def main():
    """
    Start the RCIP Recipe Viewer Flask server.

    Initializes the Flask application, checks for existing recipes,
    and starts the development server. Displays startup information
    including recipe count and access URL.

    Server Configuration:
        - Host: 0.0.0.0 (accessible from all interfaces)
        - Port: 5000
        - Debug mode: Enabled
        - Reloader: Disabled for simplicity

    Startup Process:
        1. Display application header
        2. Check recipes directory exists (create if needed)
        3. Count existing recipe files
        4. Display startup information
        5. Start Flask development server

    Note:
        Press Ctrl+C to stop the server.
    """

    print("\n" + "="*60)
    print("🍳 RCIP Recipe Viewer")
    print("="*60)
    print(f"📁 Recipes folder: {RECIPES_DIR.absolute()}")

    # Check for recipes
    if not RECIPES_DIR.exists():
        print(f"⚠️  Folder {RECIPES_DIR} not found, creating...")
        RECIPES_DIR.mkdir(parents=True, exist_ok=True)

    recipes = list(RECIPES_DIR.glob("*.rcip"))
    print(f"📊 Found recipes: {len(recipes)}")

    if len(recipes) == 0:
        print("\n💡 Tip: Run rcip_agent.py to add recipes!")

    print("\n🌐 Starting server...")
    print("📱 Open in browser: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop")
    print("="*60 + "\n")

    # Start Flask
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # Disable reloader for simplicity
    )


if __name__ == "__main__":
    main()
