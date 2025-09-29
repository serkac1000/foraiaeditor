
#!/usr/bin/env python3
"""
Build comprehensive RAG index for MIT App Inventor documentation
Run this script to expand the documentation database
"""

import json
import os
from rag_system import MITAppInventorRAG

def build_comprehensive_index():
    """Build a comprehensive RAG index with detailed MIT App Inventor documentation"""
    
    rag = MITAppInventorRAG()
    
    # Extended documentation with more components and details
    extended_docs = [
        # User Interface Components
        {
            "category": "Components",
            "subcategory": "User Interface",
            "title": "CheckBox Component",
            "content": "CheckBox allows users to select/deselect options. Properties include Checked, Text, FontSize, TextColor, BackgroundColor. Events: Changed, GotFocus, LostFocus. Use for settings, preferences, or multi-select options.",
            "properties": ["Checked", "Text", "FontSize", "TextColor", "BackgroundColor", "Width", "Height", "Enabled", "Visible"],
            "events": ["Changed", "GotFocus", "LostFocus"]
        },
        {
            "category": "Components",
            "subcategory": "User Interface",
            "title": "Slider Component", 
            "content": "Slider allows users to select numeric values by dragging. Properties include MinValue, MaxValue, ThumbPosition, ColorLeft, ColorRight. Events: PositionChanged. Use for volume controls, ratings, or numeric input.",
            "properties": ["MinValue", "MaxValue", "ThumbPosition", "ColorLeft", "ColorRight", "Width", "Height"],
            "events": ["PositionChanged"]
        },
        {
            "category": "Components",
            "subcategory": "User Interface",
            "title": "PasswordTextBox Component",
            "content": "PasswordTextBox is for secure text entry. Similar to TextBox but hides input characters. Properties include PasswordVisible, Text, Hint, FontSize. Use for login screens and secure data entry.",
            "properties": ["PasswordVisible", "Text", "Hint", "FontSize", "TextColor", "BackgroundColor", "Width", "Height"],
            "events": ["GotFocus", "LostFocus"]
        },
        
        # Layout Components
        {
            "category": "Components",
            "subcategory": "Layout",
            "title": "TableArrangement",
            "content": "TableArrangement organizes components in rows and columns like a table. Properties include Rows, Columns, Width, Height. Use for grid layouts, forms, or structured data display.",
            "properties": ["Rows", "Columns", "Width", "Height", "BackgroundColor", "Visible"],
            "events": []
        },
        {
            "category": "Components", 
            "subcategory": "Layout",
            "title": "ScrollArrangement",
            "content": "ScrollArrangement allows content to scroll when it exceeds screen size. Properties include Width, Height, BackgroundColor. Use for long content that needs scrolling capability.",
            "properties": ["Width", "Height", "BackgroundColor", "Visible"],
            "events": []
        },
        
        # Drawing and Animation
        {
            "category": "Components",
            "subcategory": "Drawing and Animation",
            "title": "Ball Component",
            "content": "Ball is a moving sprite for games and animations. Properties include X, Y, Speed, Heading, Radius, PaintColor. Events: CollidedWith, EdgeReached, Flung, TouchDown, TouchUp. Use for games and interactive animations.",
            "properties": ["X", "Y", "Speed", "Heading", "Radius", "PaintColor", "Visible", "Enabled"],
            "events": ["CollidedWith", "EdgeReached", "Flung", "TouchDown", "TouchUp"],
            "methods": ["Bounce", "MoveIntoBounds", "MoveTo", "PointInDirection", "PointTowards"]
        },
        {
            "category": "Components",
            "subcategory": "Drawing and Animation", 
            "title": "ImageSprite Component",
            "content": "ImageSprite displays moving images for games and animations. Properties include Picture, X, Y, Speed, Heading, Width, Height. Events: CollidedWith, EdgeReached, Flung, TouchDown, TouchUp. Use for game characters and animated objects.",
            "properties": ["Picture", "X", "Y", "Speed", "Heading", "Width", "Height", "Visible", "Enabled"],
            "events": ["CollidedWith", "EdgeReached", "Flung", "TouchDown", "TouchUp"],
            "methods": ["Bounce", "MoveIntoBounds", "MoveTo", "PointInDirection", "PointTowards"]
        },
        
        # Media Components
        {
            "category": "Components",
            "subcategory": "Media",
            "title": "Sound Component",
            "content": "Sound plays audio files in your app. Properties include Source, MinimumInterval, Volume. Methods: Play, Pause, Resume, Stop. Events: SoundError. Use for background music, sound effects, or audio feedback.",
            "properties": ["Source", "MinimumInterval", "Volume"],
            "events": ["SoundError"],
            "methods": ["Play", "Pause", "Resume", "Stop", "Vibrate"]
        },
        {
            "category": "Components",
            "subcategory": "Media",
            "title": "VideoPlayer Component",
            "content": "VideoPlayer displays and controls video playback. Properties include Source, Width, Height, Volume, FullScreen. Events: Completed. Methods: GetDuration, SeekTo, Start, Pause, Stop. Use for tutorials, entertainment, or educational content.",
            "properties": ["Source", "Width", "Height", "Volume", "FullScreen", "Visible"],
            "events": ["Completed"],
            "methods": ["GetDuration", "SeekTo", "Start", "Pause", "Stop"]
        },
        
        # Storage Components
        {
            "category": "Components",
            "subcategory": "Storage",
            "title": "TinyDB Component",
            "content": "TinyDB provides simple data storage for your app. Methods: StoreValue, GetValue, ClearTag, ClearAll. Use for saving user preferences, game scores, or app settings that persist between sessions.",
            "properties": ["Namespace"],
            "methods": ["StoreValue", "GetValue", "ClearTag", "ClearAll", "GetTags"]
        },
        {
            "category": "Components",
            "subcategory": "Storage", 
            "title": "File Component",
            "content": "File component handles file operations. Methods: ReadFrom, SaveFile, AppendToFile, Delete. Events: AfterFileSaved, GotText. Use for reading/writing text files, importing/exporting data.",
            "properties": ["DefaultFileName", "ReadPermission", "WritePermission"],
            "events": ["AfterFileSaved", "GotText"],
            "methods": ["ReadFrom", "SaveFile", "AppendToFile", "Delete"]
        },
        
        # Blocks Documentation  
        {
            "category": "Blocks",
            "subcategory": "Variables",
            "title": "Variable Blocks",
            "content": "Variables store data in your app. Create variables with 'initialize global [name] to [value]'. Use 'set global [name] to [value]' to change values. Use 'get global [name]' to retrieve values.",
            "block_type": "variable",
            "usage": "initialize global score to 0, set global score to (get global score + 1)"
        },
        {
            "category": "Blocks",
            "subcategory": "Procedures",
            "title": "Procedure Blocks", 
            "content": "Procedures are reusable code blocks. Create with 'to [procedure name] do'. Call with 'call [procedure name]'. Use parameters for input values. Use return values for output.",
            "block_type": "procedure",
            "usage": "to calculateScore do [actions], call calculateScore"
        },
        {
            "category": "Blocks",
            "subcategory": "Math",
            "title": "Math Blocks",
            "content": "Math blocks perform calculations. Basic operations: +, -, *, /. Advanced: random integer, square root, absolute value, trigonometry. Use for calculations, game logic, and data processing.",
            "block_type": "math",
            "usage": "random integer from 1 to 10, sqrt of 16, abs of -5"
        },
        {
            "category": "Blocks",
            "subcategory": "Text", 
            "title": "Text Blocks",
            "content": "Text blocks manipulate strings. Operations: join text, length of text, substring, contains, split. Use for text processing, formatting, and string manipulation in your app.",
            "block_type": "text",
            "usage": "join 'Hello' and 'World', length of 'text', contains 'app' in 'apple'"
        },
        
        # Color and Styling
        {
            "category": "Properties",
            "subcategory": "Colors",
            "title": "Material Design Colors",
            "content": "Use Material Design colors for modern apps. Primary colors: #2196F3 (blue), #4CAF50 (green), #FF9800 (orange), #F44336 (red), #9C27B0 (purple). Accent colors: #03DAC6 (teal), #FF4081 (pink).",
            "examples": ["#2196F3 (Material Blue)", "#4CAF50 (Material Green)", "#FF9800 (Material Orange)", "#F44336 (Material Red)", "#9C27B0 (Material Purple)"]
        },
        {
            "category": "Properties",
            "subcategory": "Typography",
            "title": "Font Sizes",
            "content": "Font sizes in MIT App Inventor: 14 (small text), 18 (normal text), 24 (large text), 32 (title text). Use consistent font sizes for better UI design. Larger sizes for headers, smaller for details.",
            "values": ["14 (small)", "18 (normal)", "24 (large)", "32 (title)", "48 (display)"]
        }
    ]
    
    # Add extended documentation to existing docs
    rag.documentation.extend(extended_docs)
    rag.save_index()
    
    print(f"✅ Built comprehensive RAG index with {len(rag.documentation)} total entries")
    print("📚 Documentation categories:")
    
    categories = {}
    for doc in rag.documentation:
        category = doc.get('category', 'Unknown')
        if category not in categories:
            categories[category] = set()
        categories[category].add(doc.get('subcategory', 'General'))
    
    for category, subcategories in categories.items():
        print(f"  📁 {category}: {', '.join(sorted(subcategories))}")

if __name__ == "__main__":
    print("🔧 Building comprehensive MIT App Inventor RAG index...")
    build_comprehensive_index()
    print("✅ RAG index build complete!")
