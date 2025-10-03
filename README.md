# 🍳 RCIP Recipe Viewer

A modern, web-based recipe viewer for the RCIP (Recipe Content Interchange Protocol) format. This application provides an intuitive interface for browsing, searching, and managing recipe collections with support for file uploads and detailed recipe viewing.

## ✨ Features

- **📱 Modern Web Interface**: Clean, responsive design with search functionality
- **📁 File Upload**: Drag-and-drop interface for uploading new RCIP recipe files
- **🔍 Recipe Search**: Real-time search through recipe names
- **📊 Statistics Dashboard**: Overview of total recipes, ingredients, and cooking steps
- **🍽️ Detailed Recipe View**: Complete recipe display with ingredients, instructions, and metadata
- **⚠️ Allergen Warnings**: Automatic detection and display of allergen information
- **🖨️ Print Support**: Built-in print functionality for recipes
- **📱 Mobile Friendly**: Responsive design that works on all devices

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd rcip_viewer
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python recip_viewer.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 📁 Project Structure

```
rcip_viewer/
├── recip_viewer.py          # Main application file
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore rules
├── README.md               # This file
├── output/                 # Recipe files directory (auto-created)
└── venv/                   # Virtual environment (if created)
```

## 🎯 Usage

### Viewing Recipes

1. **Main Page**: Displays all available recipes in a grid layout
2. **Search**: Use the search bar to filter recipes by name
3. **Statistics**: View total recipes, ingredients, and cooking steps
4. **Recipe Cards**: Click any recipe card to view full details

### Uploading New Recipes

1. **Upload Form**: Use the upload section on the main page
2. **File Selection**: Click "Choose .rcip file" to select a recipe file
3. **Validation**: The system automatically validates RCIP format
4. **Success**: Uploaded recipes appear immediately in the interface

### Recipe Details

- **Ingredients**: Interactive checklist with allergen warnings
- **Instructions**: Step-by-step cooking instructions with timing
- **Metadata**: Cooking time, servings, difficulty level
- **JSON View**: Raw RCIP format for developers
- **Print**: Browser print functionality for physical copies

## 🔧 Configuration

### Recipe Directory

The application automatically looks for recipes in the `../output` directory (parent folder). You can modify this in `recip_viewer.py`:

```python
RECIPES_DIR = Path("../output")  # Change this path as needed
```

### Server Settings

Default server configuration:
- **Host**: 0.0.0.0 (accessible from all interfaces)
- **Port**: 5000
- **Debug**: Enabled
- **Reloader**: Disabled

To modify server settings, edit the `main()` function in `recip_viewer.py`.

## 📋 RCIP Format Support

The application supports the RCIP (Recipe Content Interchange Protocol) format with the following features:

### Required Fields
- `rcip_version`: Format version
- `meta`: Recipe metadata (name, description, author, etc.)
- `ingredients`: List of ingredients with amounts and allergens
- `steps`: Cooking instructions with timing and parameters

### Supported Metadata
- Recipe name and description
- Author information
- Cooking time and difficulty
- Serving size and portions
- Source URLs
- Allergen information

### File Validation
- JSON format validation
- Required field checking
- RCIP format compliance
- Automatic error reporting

## 🛠️ Development

### Adding New Features

The application is built with Flask and uses embedded HTML templates. Key areas for extension:

1. **Templates**: Modify `INDEX_TEMPLATE` and `RECIPE_TEMPLATE` for UI changes
2. **Routes**: Add new Flask routes for additional functionality
3. **Validation**: Extend `validate_rcip_file()` for additional checks
4. **Styling**: Update CSS in the template sections

### Code Structure

```python
# Helper Functions
def allowed_file(filename)           # File extension validation
def validate_rcip_file(filepath)     # RCIP format validation

# Data Functions  
def load_recipes()                   # Load all recipes from directory
def calculate_stats(recipes)         # Calculate statistics

# Flask Routes
@app.route('/')                      # Main page
@app.route('/recipe/<filename>')    # Recipe detail page
@app.route('/upload', methods=['POST'])  # File upload
@app.route('/static/<path:filename>')    # Static files

# Main Function
def main()                          # Server startup
```

## 🐛 Troubleshooting

### Common Issues

**"No recipes found"**
- Ensure recipe files are in the correct directory (`../output`)
- Check that files have `.rcip` extension
- Verify files are valid JSON format

**"Upload failed"**
- Ensure file has `.rcip` extension
- Check file is valid RCIP format
- Verify file permissions

**"Server won't start"**
- Check Python version (3.8+ required)
- Verify all dependencies are installed
- Check port 5000 is not in use

**"Page not loading"**
- Clear browser cache
- Check server is running
- Verify correct URL (http://localhost:5000)

### Debug Mode

The application runs in debug mode by default. This provides:
- Detailed error messages
- Automatic reloading on code changes
- Enhanced logging

## 📝 API Reference

### Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Main page with recipe list |
| `/recipe/<filename>` | GET | Recipe detail page |
| `/upload` | POST | File upload handler |
| `/static/<path>` | GET | Static file serving |

### Template Variables

**Main Page (`/`)**
- `recipes`: List of recipe data
- `stats`: Statistics dictionary

**Recipe Page (`/recipe/<filename>`)**
- `recipe`: Complete recipe JSON
- `allergens`: List of allergens
- `recipe_json`: Formatted JSON string

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. See the license file for details.

## 🙏 Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Uses [RCIP Format](https://github.com/rcip-format) for recipe data
- Inspired by modern web design principles

## 📞 Support

For issues, questions, or contributions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the code documentation

---

**Happy Cooking! 🍳👨‍🍳**
