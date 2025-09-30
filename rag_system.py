
import json
import os
import logging
from typing import List, Dict, Any
import re

logger = logging.getLogger(__name__)

class MITAppInventorRAG:
    """RAG system for MIT App Inventor documentation"""
    
    def __init__(self, index_file='mit_app_inventor_rag_index.json'):
        self.index_file = index_file
        self.documentation = []
        self.load_index()
    
    def load_index(self):
        """Load RAG index from file"""
        try:
            if os.path.exists(self.index_file):
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self.documentation = json.load(f)
                logger.info(f"✅ Loaded {len(self.documentation)} documentation entries")
            else:
                logger.warning("⚠️  RAG index file not found, creating default documentation")
                self.create_default_documentation()
        except Exception as e:
            logger.error(f"Error loading RAG index: {e}")
            self.create_default_documentation()
    
    def create_default_documentation(self):
        """Create default MIT App Inventor documentation"""
        self.documentation = [
            {
                "category": "Components",
                "subcategory": "User Interface",
                "title": "Button Component",
                "content": "Button components are clickable elements that trigger events. Properties include Text, BackgroundColor, TextColor, FontSize, Width, Height. Events: Click, GotFocus, LostFocus. Use proper naming like Button1, Button2, etc.",
                "properties": ["Text", "BackgroundColor", "TextColor", "FontSize", "Width", "Height", "Enabled", "Visible"],
                "events": ["Click", "GotFocus", "LostFocus"]
            },
            {
                "category": "Components",
                "subcategory": "User Interface", 
                "title": "Label Component",
                "content": "Label components display text to users. Properties include Text, TextColor, FontSize, Width, Height, TextAlignment. Use for displaying information, titles, or instructions.",
                "properties": ["Text", "TextColor", "FontSize", "Width", "Height", "TextAlignment", "Visible"],
                "events": []
            },
            {
                "category": "Components",
                "subcategory": "Layout",
                "title": "HorizontalArrangement",
                "content": "HorizontalArrangement organizes components in a horizontal row. Properties include AlignHorizontal, AlignVertical, Width, Height, BackgroundColor. Essential for creating layouts.",
                "properties": ["AlignHorizontal", "AlignVertical", "Width", "Height", "BackgroundColor", "Visible"],
                "events": []
            },
            {
                "category": "Components", 
                "subcategory": "Layout",
                "title": "VerticalArrangement",
                "content": "VerticalArrangement organizes components in a vertical column. Properties include AlignHorizontal, AlignVertical, Width, Height, BackgroundColor. Use for stacking components vertically.",
                "properties": ["AlignHorizontal", "AlignVertical", "Width", "Height", "BackgroundColor", "Visible"],
                "events": []
            },
            {
                "category": "Components",
                "subcategory": "Drawing and Animation",
                "title": "Canvas Component",
                "content": "Canvas provides a drawing surface for graphics and touch interactions. Properties include Width, Height, BackgroundColor, LineWidth, PaintColor. Events: Dragged, Touched, Flung. Methods: DrawCircle, DrawLine, DrawPoint, Clear.",
                "properties": ["Width", "Height", "BackgroundColor", "LineWidth", "PaintColor", "TextAlignment"],
                "events": ["Dragged", "Touched", "Flung"],
                "methods": ["DrawCircle", "DrawLine", "DrawPoint", "Clear", "Save", "SaveAs"]
            },
            {
                "category": "Components",
                "subcategory": "User Interface",
                "title": "TextBox Component", 
                "content": "TextBox allows users to input text. Properties include Text, Hint, FontSize, TextColor, BackgroundColor, NumbersOnly, Multiline. Events: GotFocus, LostFocus.",
                "properties": ["Text", "Hint", "FontSize", "TextColor", "BackgroundColor", "NumbersOnly", "Multiline", "Width", "Height"],
                "events": ["GotFocus", "LostFocus"]
            },
            {
                "category": "Components",
                "subcategory": "User Interface", 
                "title": "Image Component",
                "content": "Image displays pictures in your app. Properties include Picture, Width, Height, ScalePictureToFit, Animation. Events: Click. Use for logos, icons, or decorative images.",
                "properties": ["Picture", "Width", "Height", "ScalePictureToFit", "Animation", "Visible"],
                "events": ["Click"]
            },
            {
                "category": "Components",
                "subcategory": "User Interface",
                "title": "Notifier Component",
                "content": "Notifier displays alerts, messages, and dialogs to users. Methods: ShowAlert, ShowChooseDialog, ShowTextDialog, ShowMessageDialog. Essential for user feedback and interactions.",
                "properties": ["BackgroundColor", "TextColor", "Title"],
                "methods": ["ShowAlert", "ShowChooseDialog", "ShowTextDialog", "ShowMessageDialog"]
            },
            {
                "category": "Blocks",
                "subcategory": "Events",
                "title": "Button Click Events",
                "content": "Button click events are triggered when users tap buttons. Use 'when Button.Click' blocks to define what happens when buttons are pressed. Connect to other blocks for functionality.",
                "block_type": "event",
                "usage": "when Button1.Click do [actions]"
            },
            {
                "category": "Blocks",
                "subcategory": "Control",
                "title": "If-Then Blocks",
                "content": "If-then blocks create conditional logic. Use for making decisions in your app. Format: 'if [condition] then [action]'. Can be extended with 'else' for alternative actions.",
                "block_type": "control",
                "usage": "if [condition] then [do something] else [do something else]"
            },
            {
                "category": "Properties", 
                "subcategory": "Colors",
                "title": "Color Values",
                "content": "Colors in MIT App Inventor use hex values like #FF0000 for red, #00FF00 for green, #0000FF for blue. Common colors: #FFFFFF (white), #000000 (black), #808080 (gray). Use for BackgroundColor, TextColor properties.",
                "examples": ["#FF0000 (red)", "#00FF00 (green)", "#0000FF (blue)", "#FFFFFF (white)", "#000000 (black)"]
            },
            {
                "category": "Properties",
                "subcategory": "Sizing", 
                "title": "Width and Height",
                "content": "Width and Height can be set as pixels (e.g., 200), percentage (e.g., 50%), or special values: -1 (Automatic), -2 (Fill parent), -3 (Fit contents). Use Fill parent (-2) for full width/height.",
                "values": ["-1 (Automatic)", "-2 (Fill parent)", "-3 (Fit contents)", "pixels (e.g., 200)", "percentage (e.g., 50%)"]
            },
            {
                "category": "Apps",
                "subcategory": "Examples",
                "title": "Calculator App",
                "content": "A simple calculator app can be built using buttons for numbers and operations, and a label to display the result.",
                "properties": [],
                "events": []
            },
            {
                "category": "Blocks",
                "subcategory": "Examples",
                "title": "Change Screen Background on Button Click",
                "content": "Example of changing the screen background color when a button is clicked. Prompt: 'Change screen background to green'. Expected Block Sequence: Event: 'when Button1.Click', Method/Setter: 'call Screen1.BackgroundColor = &HFF00FF00'",
                "examples": [
                    {
                        "prompt": "Change screen background to green",
                        "block_sequence": [
                            {"type": "event", "name": "when Button1.Click"},
                            {"type": "method_setter", "name": "Screen1.BackgroundColor", "value": "&HFF00FF00"}
                        ]
                    }
                ]
            }
        ]
        self.save_index()
    
    def save_index(self):
        """Save documentation index to file"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.documentation, f, indent=2)
            logger.info(f"✅ Saved RAG index with {len(self.documentation)} entries")
        except Exception as e:
            logger.error(f"Error saving RAG index: {e}")
    
    def search_documentation(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search documentation based on query"""
        query = query.lower()
        results = []
        
        for doc in self.documentation:
            score = 0
            
            # Search in title
            if query in doc.get('title', '').lower():
                score += 10
            
            # Search in content
            if query in doc.get('content', '').lower():
                score += 5
            
            # Search in category/subcategory
            if query in doc.get('category', '').lower():
                score += 3
            if query in doc.get('subcategory', '').lower():
                score += 3
            
            # Search in properties
            properties = doc.get('properties', [])
            for prop in properties:
                if query in prop.lower():
                    score += 2
            
            # Search in events
            events = doc.get('events', [])
            for event in events:
                if query in event.lower():
                    score += 2
            
            if score > 0:
                results.append({
                    'doc': doc,
                    'score': score
                })
        
        # Sort by score and return top results
        results.sort(key=lambda x: x['score'], reverse=True)
        return [r['doc'] for r in results[:max_results]]
    
    def get_enhanced_prompt(self, original_prompt: str) -> str:
        """Enhance prompt with relevant documentation"""
        # Extract key terms from prompt for searching
        search_terms = self.extract_key_terms(original_prompt)
        
        relevant_docs = []
        for term in search_terms:
            docs = self.search_documentation(term, max_results=2)
            relevant_docs.extend(docs)
        
        # Remove duplicates
        unique_docs = []
        seen_titles = set()
        for doc in relevant_docs:
            if doc['title'] not in seen_titles:
                unique_docs.append(doc)
                seen_titles.add(doc['title'])
        
        if not unique_docs:
            return original_prompt
        
        # Build enhanced prompt
        enhancement = "\n\n=== MIT App Inventor Documentation Context ===\n"
        
        for doc in unique_docs[:3]:  # Limit to top 3 most relevant
            enhancement += f"\n**{doc['title']}:**\n"
            enhancement += f"{doc['content']}\n"
            
            if doc.get('properties'):
                enhancement += f"Properties: {', '.join(doc['properties'])}\n"
            
            if doc.get('events'):
                enhancement += f"Events: {', '.join(doc['events'])}\n"
        
        enhancement += "\n=== Use this documentation to create accurate MIT App Inventor components ===\n"
        
        return original_prompt + enhancement
    
    def extract_key_terms(self, prompt: str) -> List[str]:
        """Extract key terms from prompt for documentation search"""
        # Common MIT App Inventor terms
        terms = []
        prompt_lower = prompt.lower()
        
        # Component types
        component_types = ['button', 'label', 'canvas', 'image', 'textbox', 'slider', 'checkbox', 'notifier']
        for comp in component_types:
            if comp in prompt_lower:
                terms.append(comp)
        
        # Common features
        features = ['click', 'color', 'draw', 'paint', 'layout', 'arrangement', 'touch', 'input']
        for feature in features:
            if feature in prompt_lower:
                terms.append(feature)
        
        # App types
        app_types = ['calculator', 'drawing', 'quiz', 'game', 'paint']
        for app_type in app_types:
            if app_type in prompt_lower:
                terms.append(app_type)
        
        return terms[:5]  # Limit to 5 most relevant terms

# Global RAG instance
mit_rag = MITAppInventorRAG()
