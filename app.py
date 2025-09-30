import os
import json
import logging
import zipfile
import io
import base64
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file

# Try to import AI libraries with fallbacks
try:
    import google.generativeai as genai
    from google.generativeai import types
    GEMINI_AVAILABLE = True
    print("Gemini AI available")
except ImportError as e:
    print(f"Gemini AI not available: {e}")
    GEMINI_AVAILABLE = False
    genai = None
    types = None

try:
    import requests
    REQUESTS_AVAILABLE = True
    print("Requests library available")
except ImportError:
    print("Requests library not available")
    REQUESTS_AVAILABLE = False
    requests = None

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Import RAG system
try:
    from rag_system import mit_rag
    RAG_AVAILABLE = True
    print("MIT App Inventor RAG system available")
except ImportError as e:
    print(f"RAG system not available: {e}")
    RAG_AVAILABLE = False
    mit_rag = None

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'default-secret-key-change-in-production')

# Configuration file path
CONFIG_FILE = 'config.json'

# Default configuration
DEFAULT_CONFIG = {
    'gemini_api_key': '',
    'huggingface_api_key': '',
    'groq_api_key': '',
    'selected_api': 'gemini',
    'selected_model': 'default'
}

def load_config():
    """Load configuration from file"""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                return {**DEFAULT_CONFIG, **config}
    except Exception as e:
        logger.error(f"Error loading config: {e}")
    return DEFAULT_CONFIG.copy()

def save_config(config):
    """Save configuration to file"""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving config: {e}")
        return False

def get_api_client(api_name, api_key, model_name):
    """Initialize API client based on selection"""
    if api_name == 'gemini':
        if not GEMINI_AVAILABLE:
            return None
        if not api_key:
            api_key = os.environ.get('GEMINI_API_KEY')
        if api_key and genai:
            genai.configure(api_key=api_key)
            return genai.GenerativeModel(model_name)
    elif api_name == 'huggingface':
        if not REQUESTS_AVAILABLE:
            return None
        if not api_key:
            api_key = os.environ.get('HUGGINGFACE_API_KEY')
        if api_key:
            return {'api_key': api_key, 'type': 'huggingface'}  # Custom client object
    return None

def get_model_name(api_name, model_selection):
    """Get the actual model name based on API and selection"""
    model_mapping = {
        'gemini': {
            'default': 'gemini-2.5-flash',
            'fast': 'gemini-2.5-flash',
            'quality': 'gemini-2.5-pro',
            'latest': 'gemini-2.5-flash'
        },
        'huggingface': {
            'default': 'microsoft/DialoGPT-large',
            'fast': 'microsoft/DialoGPT-medium',
            'quality': 'microsoft/DialoGPT-large'
        },
        'groq': {
            'default': 'llama3-8b-8192',
            'fast': 'llama3-8b-8192',
            'quality': 'llama3-70b-8192'
        }
    }

    logger.debug(f"🔧 Model mapping: '{model_selection}' -> '{model_mapping.get(api_name, {}).get(model_selection, 'unknown')}'")
    return model_mapping.get(api_name, {}).get(model_selection, 'default')

def generate_aia_content(prompt, config, image_data=None):
    """Generate MIT App Inventor AIA project content using AI"""
    try:
        api_name = config.get('selected_api', 'gemini')
        model_selection = config.get('selected_model', 'default')

        logger.debug(f"🔍 DEBUG: Selected API = '{api_name}'")

        # Enhanced prompt for better AIA generation with RAG
        base_prompt = f"Create a complete MIT App Inventor project for: {prompt}"

        # Use RAG to enhance prompt with relevant documentation
        if RAG_AVAILABLE and mit_rag:
            enhanced_prompt = mit_rag.get_enhanced_prompt(base_prompt)
        else:
            enhanced_prompt = base_prompt

        if image_data:
            enhanced_prompt += "\n\nAn image has been provided as a design reference. Use the colors and styles from the image to influence the design of the app's components, particularly buttons. Do not add the image to the app as an asset unless specifically requested."

        enhanced_prompt += f"""
Requirements:
- Generate EXACTLY 3-5 interactive buttons with meaningful names
- Include proper color styling (background colors, text colors)
- Create functional button click events that show notifications or change text
- Use proper MIT App Inventor component naming (Button1, Button2, etc.)
- Include a Screen1 with proper layout
- Make the app colorful and visually appealing
- Ensure all components have proper properties set

Generate the response as a JSON object with this exact structure:
{{
  "project_name": "AppName",
  "screen_properties": {{
    "BackgroundColor": "#FFFFFF",
    "Title": "App Title"
  }},
  "components": [
    {{
      "type": "Button",
      "name": "Button1",
      "properties": {{
        "Text": "Button Text",
        "BackgroundColor": "&HFF4CAF50",
        "TextColor": "&HFFFFFFFF",
        "Width": -2,
        "Height": -2
      }}
    }}
  ],
  "blocks": [
    {{
      "type": "when_click",
      "component": "Button1",
      "action": "show_notification",
      "message": "Button clicked!"
    }}
  ]
}}

Make it creative and functional!
"""

        # Get API client and model
        api_key = config.get(f'{api_name}_api_key', '')
        model_name = get_model_name(api_name, model_selection)
        client = get_api_client(api_name, api_key, model_name)

        if not client:
            return None, f"Failed to initialize {api_name} client. Check API key."

        # Generate content based on API
        if api_name == 'gemini':
            if not GEMINI_AVAILABLE or not client:
                return None, "Gemini AI is not available. Please install google-generativeai package."

            try:
                # Set a timeout for the generation request
                import signal
                import time
                
                def timeout_handler(signum, frame):
                    raise TimeoutError("Generation request timed out")
                
                # Set timeout to 25 seconds (less than worker timeout)
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(25)
                
                try:
                    if image_data:
                        # For image processing, use a simpler generation config
                        response = client.generate_content(
                            contents=[enhanced_prompt, image_data]
                        )
                    else:
                        response = client.generate_content(
                            contents=enhanced_prompt,
                            generation_config=types.GenerationConfig(
                                response_mime_type="application/json"
                            )
                        )
                    result = response.text if response.text else None
                finally:
                    signal.alarm(0)  # Cancel the alarm
                    
            except TimeoutError:
                logger.error("Generation request timed out")
                # Fallback to a simple app without image processing
                fallback_result = {
                    "project_name": "SimpleApp",
                    "screen_properties": {
                        "BackgroundColor": "&HFFFFFFFF",
                        "Title": "My App"
                    },
                    "components": [
                        {
                            "type": "Button",
                            "name": "Button1",
                            "properties": {
                                "Text": "Click Me",
                                "BackgroundColor": "&HFF4CAF50",
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        },
                        {
                            "type": "Button",
                            "name": "Button2",
                            "properties": {
                                "Text": "Hello",
                                "BackgroundColor": "&HFF2196F3",
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        },
                        {
                            "type": "Button",
                            "name": "Button3",
                            "properties": {
                                "Text": "World",
                                "BackgroundColor": "&HFFFF9800",
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        }
                    ],
                    "blocks": [
                        {
                            "type": "when_click",
                            "component": "Button1",
                            "action": "show_notification",
                            "message": "Button 1 clicked!"
                        },
                        {
                            "type": "when_click",
                            "component": "Button2",
                            "action": "show_notification",
                            "message": "Hello there!"
                        },
                        {
                            "type": "when_click",
                            "component": "Button3",
                            "action": "show_notification",
                            "message": "World greetings!"
                        }
                    ]
                }
                return fallback_result, None
            except Exception as e:
                logger.error(f"Gemini generation error: {e}")
                return None, f"Gemini API error: {str(e)}"

        elif api_name == 'huggingface':
            if not REQUESTS_AVAILABLE:
                return None, "Requests library is not available. Please install requests package."

            # Use Hugging Face Inference API

            api_url = f"https://api-inference.huggingface.co/models/{model_name}"
            headers = {"Authorization": f"Bearer {client['api_key']}"}

            # Format prompt for text generation
            response = requests.post(
                api_url,
                headers=headers,
                json={"inputs": enhanced_prompt, "parameters": {"max_new_tokens": 500, "temperature": 0.7}},
                timeout=120 # Add timeout for Hugging Face requests
            )

            if response.status_code == 200:
                result_data = response.json()
                if isinstance(result_data, list) and len(result_data) > 0:
                    generated_text = result_data[0].get('generated_text', '')
                    # Try to extract JSON from the generated text
                    try:
                        # Look for JSON in the response
                        import re
                        json_match = re.search(r'\{.*\}', generated_text, re.DOTALL)
                        if json_match:
                            result = json_match.group()
                        else:
                            # Fallback: create a simple JSON structure
                            result = '{"project_name": "SimpleApp", "screen_properties": {"BackgroundColor": "#FFFFFF", "Title": "My App"}, "components": [{"type": "Button", "name": "Button1", "properties": {"Text": "Click Me", "BackgroundColor": "#4CAF50", "TextColor": "#FFFFFF"}}], "blocks": [{"type": "when_click", "component": "Button1", "action": "show_notification", "message": "Hello from Button 1!"}]}'
                    except:
                        result = '{"project_name": "SimpleApp", "screen_properties": {"BackgroundColor": "#FFFFFF", "Title": "My App"}, "components": [{"type": "Button", "name": "Button1", "properties": {"Text": "Click Me", "BackgroundColor": "#4CAF50", "TextColor": "#FFFFFF"}}], "blocks": [{"type": "when_click", "component": "Button1", "action": "show_notification", "message": "Hello from Button 1!"}]}'
                else:
                    result = None
            else:
                logger.error(f"Hugging Face API error: {response.status_code} - {response.text}")
                result = None

        else:
            return None, f"API {api_name} not yet implemented"

        if result:
            try:
                # Parse JSON response
                parsed_result = json.loads(result)
                logger.debug(f"✅ Successfully generated content: {len(parsed_result.get('components', []))} components")
                return parsed_result, None
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {e}")
                logger.debug(f"Raw response: {result[:200]}...")
                
                # Try to extract JSON from the response using regex
                import re
                json_match = re.search(r'\{.*\}', result, re.DOTALL)
                if json_match:
                    try:
                        parsed_result = json.loads(json_match.group())
                        logger.debug("✅ Successfully extracted JSON from response")
                        return parsed_result, None
                    except json.JSONDecodeError:
                        pass
                
                # If JSON parsing fails completely, return a fallback app
                logger.warning("Falling back to default app structure")
                fallback_result = {
                    "project_name": "GeneratedApp",
                    "screen_properties": {
                        "BackgroundColor": "&HFFFFFFFF",
                        "Title": "My Generated App"
                    },
                    "components": [
                        {
                            "type": "Button",
                            "name": "Button1",
                            "properties": {
                                "Text": "Action 1",
                                "BackgroundColor": "&HFF4CAF50",
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        },
                        {
                            "type": "Button",
                            "name": "Button2",
                            "properties": {
                                "Text": "Action 2",
                                "BackgroundColor": "&HFF2196F3", 
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        },
                        {
                            "type": "Button",
                            "name": "Button3",
                            "properties": {
                                "Text": "Action 3",
                                "BackgroundColor": "&HFFFF5722",
                                "TextColor": "&HFFFFFFFF",
                                "Width": "-2",
                                "Height": "-2"
                            }
                        }
                    ],
                    "blocks": [
                        {
                            "type": "when_click",
                            "component": "Button1",
                            "action": "show_notification",
                            "message": "Action 1 executed!"
                        },
                        {
                            "type": "when_click",
                            "component": "Button2",
                            "action": "show_notification",
                            "message": "Action 2 executed!"
                        },
                        {
                            "type": "when_click",
                            "component": "Button3",
                            "action": "show_notification",
                            "message": "Action 3 executed!"
                        }
                    ]
                }
                return fallback_result, None
        else:
            return None, "Empty response from AI service"

    except Exception as e:
        logger.error(f"Error generating content: {e}")
        return None, str(e)

def parse_aia_file(file_stream):
    """Parse an AIA file to extract its structure"""
    try:
        with zipfile.ZipFile(file_stream, 'r') as zipf:
            scm_files = [f for f in zipf.namelist() if f.endswith('.scm')]
            if not scm_files:
                return None, "No .scm file found in the AIA project"

            # For now, we only support editing the first screen
            screen_scm_path = scm_files[0]
            project_name = screen_scm_path.split('/')[-2]

            scm_content = zipf.read(screen_scm_path).decode('utf-8')
            if '$JSON' not in scm_content:
                return None, "Invalid .scm file format"

            json_start = scm_content.find('{')
            json_end = scm_content.rfind('}') + 1
            if json_start == -1 or json_end == -1:
                return None, "Could not find JSON content in .scm file"

            project_data = json.loads(scm_content[json_start:json_end])

            # Also read the blocks file
            bky_files = [f for f in zipf.namelist() if f.endswith('.bky')]
            if bky_files:
                bky_content = zipf.read(bky_files[0]).decode('utf-8')
            else:
                bky_content = '<xml xmlns="https://developers.google.com/blockly/xml"></xml>'

            return project_data, bky_content, project_name

    except Exception as e:
        logger.error(f"Error parsing AIA file: {e}")
        return None, str(e)

def generate_aia_additions_for_edit(prompt, config, image_data=None):
    """Generate *only* the new components and blocks requested for editing an existing AIA project using AI."""
    # This function will call the main generate_aia_content but with a modified prompt
    # that focuses only on the requested additions, not a full new project.
    # The original prompt asks for a full project. We need to prepend instructions
    # to focus only on the additions.

    # Modify the prompt to be more specific for an edit/addition task
    edit_specific_prompt = f"""
    The user wants to modify an EXISTING MIT App Inventor project.
    The existing project already has components and functionality.
    DO NOT generate a new project from scratch or repeat existing components.
    ONLY generate the NEW components and blocks based on the user's request.

    User's request: {prompt}

    Generate ONLY the JSON for the new components and blocks that should be added to the existing project.
    The JSON should have the same structure as before, but only include the additions.
    For example, if asked to add one button, only return that one button in the 'components' list.
    """

    # Reuse the main generation logic with the modified prompt
    return generate_aia_content(edit_specific_prompt, config, image_data)

def create_aia_file(project_data, project_name="MyApp", original_aia=None, bky_content=None, image_data=None):
    """Create MIT App Inventor AIA file from project data"""
    try:
        # Create a BytesIO object to store the ZIP file in memory
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            if original_aia:
                # Copy all files from the original AIA, except for the screen we are editing
                with zipfile.ZipFile(io.BytesIO(original_aia), 'r') as original_zip:
                    for item in original_zip.infolist():
                        # Avoid overwriting Screen1.scm and Screen1.bky if they exist in the original
                        # and we are regenerating them.
                        if not item.filename.endswith('Screen1.scm') and not item.filename.endswith('Screen1.bky'):
                            zipf.writestr(item, original_zip.read(item.filename))

            # 2. Create src/appinventor/ai_test/{project_name}/Screen1.scm
            # If we are editing, project_data is already the merged data
            if original_aia:
                screen_scm = generate_screen_scm(project_data)
            else:
                screen_scm = generate_screen_scm(project_data)
            zipf.writestr(f'src/appinventor/ai_test/{project_name}/Screen1.scm', screen_scm)

            # 3. Create src/appinventor/ai_test/{project_name}/Screen1.bky
            if bky_content:
                zipf.writestr(f'src/appinventor/ai_test/{project_name}/Screen1.bky', bky_content)
            else:
                screen_bky = generate_screen_bky(project_data)
                zipf.writestr(f'src/appinventor/ai_test/{project_name}/Screen1.bky', screen_bky)

            # Ensure project.properties exists
            if 'youngandroidproject/project.properties' not in zipf.namelist():
                project_properties = f"""main=appinventor.ai_test.{project_name}
name={project_name}
assets=../assets
source=../src
build=../build
"""
                zipf.writestr('youngandroidproject/project.properties', project_properties)

            # Add image to assets if an Image component was generated
            if image_data:
                has_image_component = any(c.get('type') == 'Image' for c in project_data.get('components', []))
                if has_image_component:
                    # This assumes the AI names the image file 'image.png' in the Picture property
                    zipf.writestr('assets/image.png', image_data['data'])

        zip_buffer.seek(0)
        return zip_buffer

    except Exception as e:
        logger.error(f"Error creating AIA file: {e}")
        return None

def generate_screen_scm(project_data):
    """Generate Screen1.scm file content in proper MIT App Inventor format"""
    screen_props = project_data.get('screen_properties', {})
    if 'Properties' in project_data and '$Components' in project_data['Properties']:
        components = project_data['Properties']['$Components']
    else:
        components = project_data.get('components', [])

    # Use the components as they are, with minimal modification
    # If this is an edit operation (i.e., project_data['Properties']['$Components'] exists), use that list directly
    if 'Properties' in project_data and '$Components' in project_data['Properties']:
        # This is the case when we are regenerating an SCM file from parsed data (e.g., during edit)
        components_list = project_data['Properties']['$Components']
    else:
        # This is the case when we are generating a new project from scratch
        components_list = []
        for i, component in enumerate(components):
            if not isinstance(component, dict):
                continue  # Skip invalid components

            comp_name = component.get('name', f'Button{i+1}')
            comp_type = component.get('type', 'Button')
            props = component.get('properties', {})

            # Ensure valid component name (no special characters)
            import re
            comp_name = re.sub(r'[^A-Za-z0-9]', '', comp_name)
            if not comp_name:
                comp_name = f'Button{i+1}'

            # Minimal version mapping for maximum compatibility
            version_mapping = {
                "HorizontalArrangement": "2",  # Absolute minimum
                "VerticalArrangement": "2",    # Absolute minimum
                "Button": "4",                 # Very stable version
                "Label": "2",                  # Minimal version
                "Canvas": "10",                # Conservative version
                "Notifier": "4",               # Conservative
                "Image": "2",                  # Minimal
                "TextBox": "2",                # Minimal
                "Slider": "1",                 # Stays at 1
                "CheckBox": "1",               # Stays at 1
                "Screen": "20",                # Much lower for compatibility
                "Form": "20"                   # Much lower for compatibility
            }

            comp_def = {
                "$Name": comp_name,
                "$Type": comp_type,
                "$Version": version_mapping.get(comp_type, "2")  # Always default to minimal version 2
            }

            # Add component properties with validation
            safe_props = {}
            for prop_name, prop_value in props.items():
                # Only add properties that are strings, numbers, or booleans
                if isinstance(prop_value, (str, int, float, bool)):
                    safe_props[prop_name] = str(prop_value)

            # Ensure essential properties exist to prevent load errors
            if 'Width' not in safe_props:
                safe_props['Width'] = '-2'
            if 'Height' not in safe_props:
                safe_props['Height'] = '-1'
            if 'Visible' not in safe_props:
                safe_props['Visible'] = 'True'
            if 'BackgroundColor' not in safe_props:
                safe_props['BackgroundColor'] = '&HFFFFFFFF'
            if 'TextColor' not in safe_props and comp_type in ['Button', 'Label', 'TextBox']:
                safe_props['TextColor'] = '&HFF00000'
            if comp_type == 'Button' and 'Shape' not in safe_props:
                safe_props['Shape'] = '0'

            comp_def.update(safe_props)
            components_list.append(comp_def)

    # Create the complete form structure with validation
    try:
        # Validate screen properties
        bg_color = screen_props.get('BackgroundColor', '&HFFFFFFFF')
        if not isinstance(bg_color, str) or not bg_color.startswith('&H'):
            bg_color = '&HFFFFFFFF'

        title = screen_props.get('Title', 'App')
        if not isinstance(title, str):
            title = 'App'

        form_structure = {
            "authURL": ["ai2.appinventor.mit.edu"],
            "YaVersion": "231",  # Conservative version for compatibility
            "Source": "Form",
            "Properties": {
                "$Name": "Screen1",
                "$Type": "Form",
                "$Version": "20",  # Stable version
                "BackgroundColor": bg_color,
                "Title": title,
                "AlignHorizontal": "1", # Center
                "AlignVertical": "1", # Center (if applicable to Form)
                "PrimaryColor": "&HFF008079",
                "PrimaryColorDark": "&HFF00504C",
                "AccentColor": "&HFFFF6D00",
                "$Components": components_list if components_list else []
            }
        }
    except Exception as e:
        logger.error(f"Error creating form structure: {e}")
        # Fallback to minimal structure
        form_structure = {
            "authURL": ["ai2.appinventor.mit.edu"],
            "YaVersion": "231",
            "Source": "Form",
            "Properties": {
                "$Name": "Screen1",
                "$Type": "Form",
                "$Version": "20",
                "BackgroundColor": "#FFFFFF",
                "Title": "App",
                "$Components": []
            }
        }

    scm_content = f"#|\n$JSON\n{json.dumps(form_structure, separators=(',', ':'))}\n|#\n"
    return scm_content

def generate_screen_bky(project_data):
    """Generate Screen1.bky file content (blocks) in proper MIT App Inventor format"""
    blocks = project_data.get('blocks', [])

    def escape_xml(text):
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")

    bky_content = '''<xml xmlns="https://developers.google.com/blockly/xml">
'''
    y_position = 20
    for block in blocks:
        if block.get('type') == 'when_click':
            component_name = block.get('component', 'Button1')
            action = block.get('action', 'show_notification')

            if action == 'show_notification':
                message = block.get('message', 'Hello!')
                event_id, call_id, text_id = f"evt_{y_position}", f"call_{y_position}", f"text_{y_position}"

                bky_content += f'''  <block type="component_event" id="{event_id}" x="20" y="{y_position}">
    <mutation component_type="Button" instance_name="{component_name}" event_name="Click"></mutation>
    <field name="component_selector">{component_name}</field>
    <field name="event_selector">Click</field>
    <statement name="DO">
      <block type="component_method" id="{call_id}">
        <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false"></mutation>
        <field name="component_selector">Notifier1</field>
        <value name="ARG0">
          <block type="text" id="{text_id}">
            <field name="TEXT">{escape_xml(message)}</field>
          </block>
        </value>
      </block>
    </statement>
  </block>
'''
            elif action == 'set_property':
                target_property_full = block.get('target_property', 'Screen1.BackgroundColor')
                target_value = block.get('target_value', '&HFF000000')

                if '.' in target_property_full:
                    target_component, target_property = target_property_full.rsplit('.', 1)
                else:
                    target_component, target_property = "Screen1", target_property_full

                event_id, set_prop_id, value_block_id = f"evt_{y_position}", f"setprop_{y_position}", f"value_{y_position}"

                bky_content += f'''  <block type="component_event" id="{event_id}" x="20" y="{y_position}">
    <mutation component_type="Button" instance_name="{component_name}" event_name="Click"></mutation>
    <field name="component_selector">{component_name}</field>
    <field name="event_selector">Click</field>
    <statement name="DO">
      <block type="component_set_get" id="{set_prop_id}" inline="false">
        <mutation component_type="Form" set_or_get="set" property_name="{target_property}"></mutation>
        <field name="component_selector">{target_component}</field>
        <field name="property_name">{target_property}</field>
        <value name="VALUE">
          <block type="text" id="{value_block_id}">
            <field name="TEXT">{escape_xml(target_value)}</field>
          </block>
        </value>
      </block>
    </statement>
  </block>
'''
            y_position += 150

    bky_content += '</xml>'
    return bky_content

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    config = load_config()
    # Don't send full API keys to frontend, but show masked versions
    safe_config = {k: v for k, v in config.items() if 'api_key' not in k}

    # Show masked API keys if they exist
    gemini_key = config.get('gemini_api_key') or os.environ.get('GEMINI_API_KEY')
    hf_key = config.get('huggingface_api_key') or os.environ.get('HUGGINGFACE_API_KEY')

    safe_config['has_gemini_key'] = 'true' if (GEMINI_AVAILABLE and gemini_key) else 'false'
    safe_config['has_huggingface_key'] = 'true' if (REQUESTS_AVAILABLE and hf_key) else 'false'
    safe_config['gemini_key_masked'] = f"{'*' * (len(gemini_key) - 8)}{gemini_key[-8:]}" if gemini_key and len(gemini_key) > 8 else ""
    safe_config['huggingface_key_masked'] = f"{'*' * (len(hf_key) - 8)}{hf_key[-8:]}" if hf_key and len(hf_key) > 8 else ""
    safe_config['gemini_available'] = GEMINI_AVAILABLE
    safe_config['huggingface_available'] = REQUESTS_AVAILABLE
    safe_config['rag_available'] = RAG_AVAILABLE
    return jsonify(safe_config)

@app.route('/api/config', methods=['POST'])
def save_config_route():
    """Save configuration"""
    try:
        data = request.get_json()
        config = load_config()

        # Update config with provided data
        for key in ['gemini_api_key', 'huggingface_api_key', 'groq_api_key', 'selected_api', 'selected_model']:
            if key in data:
                config[key] = data[key]

        if save_config(config):
            return jsonify({'success': True, 'message': 'Configuration saved successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save configuration'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/test-key', methods=['POST'])
def test_api_key():
    """Test API key validity"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'})

        api_name = data.get('api')
        api_key = data.get('key')

        if not api_name or not api_key:
            return jsonify({'success': False, 'message': 'API name and key are required'})

        logger.debug(f"Testing API key for: {api_name}")

        # Use the 'fast' model for testing to ensure quick response
        client = get_api_client(api_name, api_key, get_model_name(api_name, 'fast'))
        if not client:
            return jsonify({'success': False, 'message': 'Failed to initialize client'})

        # Test with a simple request
        if api_name == 'gemini':
            if not GEMINI_AVAILABLE or not client:
                return jsonify({'success': False, 'message': 'Gemini AI is not available. Please install google-generativeai package.'})

            try:
                response = client.generate_content(
                    contents='Say "test successful"'
                )
                success = bool(response.text and 'test successful' in response.text.lower())
            except Exception as e:
                logger.error(f"Gemini API test error: {e}")
                success = False
                message = str(e)
        elif api_name == 'huggingface':
            if not REQUESTS_AVAILABLE:
                return jsonify({'success': False, 'message': 'Requests library is not available. Please install requests package.'})

            # Test with a simple text generation model
            api_url = "https://api-inference.huggingface.co/models/gpt2" # Using a common, small model for testing
            headers = {"Authorization": f"Bearer {api_key}"}

            try:
                response = requests.post(
                    api_url,
                    headers=headers,
                    json={"inputs": "Hello", "parameters": {"max_new_tokens": 5}},
                    timeout=30 # Timeout for the Hugging Face request
                )
                success = response.status_code == 200
            except requests.exceptions.RequestException as e:
                logger.error(f"Hugging Face API test request error: {e}")
                success = False
                message = str(e)
            except Exception as e:
                logger.error(f"Hugging Face API test error: {e}")
                success = False
                message = str(e)
        else:
            return jsonify({'success': False, 'message': f"Testing not implemented for {api_name}"})

        return jsonify({'success': success, 'message': 'API key is valid' if success else f'API key test failed: {message}'})

    except Exception as e:
        logger.error(f"Error in test_api_key: {e}")
        return jsonify({'success': False, 'message': f"API key test failed: {str(e)}"})

@app.route('/api/generate', methods=['POST'])
def generate_project():
    """Generate AIA project"""
    try:
        prompt = request.form.get('prompt', '')
        image = request.files.get('image')

        if not prompt:
            return jsonify({'success': False, 'message': 'Prompt is required'})

        config = load_config()
        logger.debug(f"🚀 Starting generation with prompt: {prompt[:50]}...")

        image_data = None
        if image:
            logger.debug(f"📷 Image uploaded: {image.filename}")
            image_data = {"mime_type": image.mimetype, "data": image.read()}

        # Generate content with image if provided
        project_data, error = generate_aia_content(prompt, config, image_data)

        if error:
            return jsonify({'success': False, 'message': error})

        if not project_data:
            return jsonify({'success': False, 'message': 'Failed to generate project data'})

        # Create AIA file
        project_name = project_data.get('project_name', 'MyApp').replace(' ', '_')
        aia_file = create_aia_file(project_data, project_name)

        if not aia_file:
            return jsonify({'success': False, 'message': 'Failed to create AIA file'})

        # Convert to base64 for download
        aia_data = base64.b64encode(aia_file.getvalue()).decode('utf-8')

        logger.debug(f"✅ Successfully generated AIA file for project: {project_name}")

        return jsonify({
            'success': True,
            'project_data': project_data,
            'aia_file': aia_data,
            'filename': f'{project_name}.aia'
        })

    except Exception as e:
        logger.error(f"Generation error: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/test-rag', methods=['POST'])
def test_rag_system():
    """Test RAG system functionality"""
    try:
        if not RAG_AVAILABLE or not mit_rag:
            return jsonify({'success': False, 'message': 'RAG system not available'})

        # Test basic functionality
        test_queries = ['button click', 'canvas drawing', 'color properties']
        test_results = []

        for query in test_queries:
            results = mit_rag.search_documentation(query, max_results=3)
            test_results.append({
                'query': query,
                'results': len(results)
            })

        docs_count = len(mit_rag.documentation)

        return jsonify({
            'success': True,
            'message': 'RAG system is working',
            'docs_count': docs_count,
            'test_results': test_results
        })

    except Exception as e:
        logger.error(f"RAG test error: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/analyze', methods=['POST'])
def analyze_project():
    """Analyze uploaded AIA project"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'})

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'})

        # Read and analyze AIA file
        file_content = file.read()

        # Enhanced analysis with format validation
        analysis = {
            'filename': file.filename,
            'size': len(file_content),
            'type': 'MIT App Inventor Project',
            'components': [],
            'screens': [],
            'blocks_info': {},  # New field for block analysis
            'is_valid_aia': False,
            'format_issues': []
        }

        try:
            # Try to extract and validate AIA structure
            with zipfile.ZipFile(io.BytesIO(file_content), 'r') as zipf:
                files = zipf.namelist()
                analysis['files'] = len(files)

                # Check for required AIA structure
                has_project_props = any('project.properties' in f for f in files)
                has_src_folder = any(f.startswith('src/') for f in files)
                scm_files = [f for f in files if f.endswith('.scm')]
                bky_files = [f for f in files if f.endswith('.bky')]

                analysis['screens'] = [f.split('/')[-1].replace('.scm', '') for f in scm_files]
                analysis['has_project_props'] = has_project_props
                analysis['has_src_folder'] = has_src_folder
                analysis['scm_files'] = len(scm_files)
                analysis['bky_files'] = len(bky_files)

                # Validate MIT App Inventor format
                if not has_project_props:
                    analysis['format_issues'].append('Missing project.properties file')
                if not has_src_folder:
                    analysis['format_issues'].append('Missing src/ folder')
                if len(scm_files) == 0:
                    analysis['format_issues'].append('No screen (.scm) files found')
                if len(bky_files) == 0:
                    analysis['format_issues'].append('No blocks (.bky) files found')

                # Try to read a screen file for component analysis
                if scm_files:
                    try:
                        scm_content = zipf.read(scm_files[0]).decode('utf-8')
                        if '$JSON' in scm_content:
                            # Extract JSON part
                            json_start = scm_content.find('{')
                            json_end = scm_content.rfind('}') + 1
                            if json_start != -1 and json_end != -1:
                                scm_json = json.loads(scm_content[json_start:json_end])
                                components = scm_json.get('Properties', {}).get('$Components', [])
                                analysis['components'] = [comp.get('$Name', 'Unknown') for comp in components if isinstance(comp, dict)]
                    except Exception as e:
                        analysis['format_issues'].append(f"Error reading screen file: {str(e)}")

                # Try to read the blocks file for block analysis
                if bky_files:
                    try:
                        bky_content = zipf.read(bky_files[0]).decode('utf-8')
                        # analysis['blocks_info']['raw_content'] = bky_content # Don't send raw content for now, might be large or sensitive

                        # Simple parsing to identify block types and associated components
                        # This is a basic example, a full parser would be more complex
                        import xml.etree.ElementTree as ET
                        root = ET.fromstring(bky_content)
                        block_analysis = {'event_handlers': [], 'method_calls': []}
                        for block in root.findall('.//block'):
                            block_type = block.get('type')
                            # Look for component name within the block (e.g., in a field or value)
                            component_field = block.find('.//field[@name="COMPONENT_SELECTOR"]') # Common field name for component
                            if component_field is None:
                                component_field = block.find('.//field[@name="component_selector"]') # Another common name
                            if component_field is None:
                                component_field = block.find('.//field[@name="component"]') # Another possible name

                            component_name = component_field.text if component_field is not None else 'UnknownComponent'

                            # Look for method name within the block
                            method_mutation = block.find('.//mutation[@method_name]') # For method calls
                            method_name = method_mutation.get('method_name') if method_mutation is not None else None

                            event_mutation = block.find('.//mutation[@event_name]') # For event handlers
                            event_name = event_mutation.get('event_name') if event_mutation is not None else None

                            if block_type and 'event' in block_type.lower():
                                block_analysis['event_handlers'].append({'component': component_name, 'event': event_name, 'block_type': block_type})
                            elif block_type and 'method' in block_type.lower():
                                block_analysis['method_calls'].append({'component': component_name, 'method': method_name, 'block_type': block_type})
                            # Add more logic here to identify other types of blocks (property setters, getters, etc.)

                        analysis['blocks_info'] = block_analysis

                    except ET.ParseError as e:
                        analysis['format_issues'].append(f"Error parsing blocks (.bky) file XML: {str(e)}")
                    except Exception as e:
                        analysis['format_issues'].append(f"Error reading blocks (.bky) file: {str(e)}")


                analysis['is_valid_aia'] = len(analysis['format_issues']) == 0

        except Exception as e:
            logger.error(f"Error analyzing ZIP: {e}")
            analysis['format_issues'].append(f"Invalid ZIP file: {str(e)}")

        return jsonify({'success': True, 'analysis': analysis})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/edit', methods=['POST'])
def edit_project():
    """Edit an existing AIA project"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'})

        file = request.files['file']
        prompt = request.form.get('prompt', '')
        image = request.files.get('image')

        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'})

        if not prompt:
            return jsonify({'success': False, 'message': 'Prompt is required'})

        original_aia_bytes = file.read()
        parsed_project_data, bky_content, project_name = parse_aia_file(io.BytesIO(original_aia_bytes))
        if not parsed_project_data:
            return jsonify({'success': False, 'message': f"Error parsing AIA file: {project_name}"})

        # Generate new components based on prompt and image
        config = load_config()
        image_data = None
        if image:
            image_data = {"mime_type": image.mimetype, "data": image.read()}

        new_project_data, error = generate_aia_additions_for_edit(prompt, config, image_data)

        if error:
            return jsonify({'success': False, 'message': error})

        # Extract the original components from the parsed data's $Components list
        original_components_raw = parsed_project_data['Properties'].get('$Components', [])
        # Convert the raw component list (with $Name, $Type, etc.) to the format expected by generate_aia_content
        # This is essentially the reverse of what generate_screen_scm does to some extent.
        original_components_for_merge = []
        for raw_comp in original_components_raw:
            if raw_comp.get('$Type') == 'Notifier': # Skip the default Notifier, as generate_screen_scm adds its own
                continue
            converted_comp = {
                'type': raw_comp.get('$Type', 'Component'),
                'name': raw_comp.get('$Name', 'Unknown'),
                'properties': {}
            }
            for key, value in raw_comp.items():
                if key not in ['$Name', '$Type', '$Version']:
                    converted_comp['properties'][key] = value
            original_components_for_merge.append(converted_comp)

        # Merge the new components with the original ones
        merged_components = original_components_for_merge
        if new_project_data and new_project_data.get('components'):
            merged_components.extend(new_project_data['components'])

        # Prepare a "new_project_data"-like structure with the merged components and original screen properties
        merged_project_data = {
            'screen_properties': parsed_project_data['Properties'],  # Use original screen props
            'components': merged_components,
            'blocks': []  # Blocks are handled separately by bky_content
        }

        # --- BLOCK MERGING LOGIC ---
        # Merge the new blocks with the original blocks in the bky_content
        if new_project_data and new_project_data.get('blocks'):
            # Parse the original bky_content to find the </xml> tag
            closing_xml_tag_index = bky_content.rfind('</xml>')
            if closing_xml_tag_index != -1:
                # Extract the new blocks as XML string using generate_screen_bky
                # This is a simplification; ideally, we'd parse the new blocks into XML elements
                # and insert them before the closing tag of the original bky_content.
                # For now, generate a full new bky with the merged project data.
                # This is acceptable as bky is XML and we can concatenate the block sections.
                temp_project_data_for_bky = {
                    'blocks': new_project_data['blocks'],
                    'components': merged_components  # Use merged components to ensure block references are valid
                }
                new_blocks_xml_snippet = generate_screen_bky(temp_project_data_for_bky).replace('<xml xmlns="https://developers.google.com/blockly/xml">', '').replace('</xml>', '').strip()

                # Insert the new blocks before the closing </xml> tag of the original content
                if new_blocks_xml_snippet: # Only add if there are new blocks
                    bky_content = bky_content[:closing_xml_tag_index] + new_blocks_xml_snippet + bky_content[closing_xml_tag_index:]
            else:
                # If no closing tag is found, it's an invalid state, but we'll append to the end as a fallback
                bky_content += generate_screen_bky(new_project_data)

        # Generate the new AIA file using the merged data
        aia_file = create_aia_file(merged_project_data, project_name, original_aia=original_aia_bytes, bky_content=bky_content)
        if not aia_file:
            return jsonify({'success': False, 'message': 'Failed to create modified AIA file'})

        return send_file(
            aia_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=f'{project_name}_modified.aia'
        )

    except Exception as e:
        logger.error(f"Edit error: {e}")
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    print("🚀 Starting MIT App Inventor AIA Generator")
    print("📱 Access the app at: http://127.0.0.1:5000")
    print("🔧 Configure your API keys in the web interface")

    app.run(host='0.0.0.0', port=5000, debug=True)