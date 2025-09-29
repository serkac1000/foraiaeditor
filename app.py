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
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
    print("✅ Gemini AI available")
except ImportError as e:
    print(f"⚠️  Gemini AI not available: {e}")
    GEMINI_AVAILABLE = False
    genai = None
    types = None

try:
    import requests
    REQUESTS_AVAILABLE = True
    print("✅ Requests library available")
except ImportError:
    print("⚠️  Requests library not available")
    REQUESTS_AVAILABLE = False
    requests = None

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Import RAG system
try:
    from rag_system import mit_rag
    RAG_AVAILABLE = True
    print("✅ MIT App Inventor RAG system available")
except ImportError as e:
    print(f"⚠️  RAG system not available: {e}")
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

def get_api_client(api_name, api_key):
    """Initialize API client based on selection"""
    if api_name == 'gemini':
        if not GEMINI_AVAILABLE:
            return None
        if not api_key:
            api_key = os.environ.get('GEMINI_API_KEY')
        if api_key and genai:
            return genai.Client(api_key=api_key)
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

def generate_aia_content(prompt, config):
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
        "BackgroundColor": "#4CAF50",
        "TextColor": "#FFFFFF",
        "Width": "-2",
        "Height": "-2"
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
        client = get_api_client(api_name, api_key)
        model_name = get_model_name(api_name, model_selection)

        if not client:
            return None, f"Failed to initialize {api_name} client. Check API key."

        # Generate content based on API
        if api_name == 'gemini':
            if not GEMINI_AVAILABLE or not client:
                return None, "Gemini AI is not available. Please install google-generativeai package."

            response = client.models.generate_content(
                model=model_name,
                contents=enhanced_prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            result = response.text if response.text else None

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
                json={"inputs": enhanced_prompt, "parameters": {"max_new_tokens": 500, "temperature": 0.7}}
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
                return None, f"Failed to parse AI response as JSON: {e}"
        else:
            return None, "Empty response from AI service"

    except Exception as e:
        logger.error(f"Error generating content: {e}")
        return None, str(e)

def create_aia_file(project_data, project_name="MyApp"):
    """Create MIT App Inventor AIA file from project data"""
    try:
        # Create a BytesIO object to store the ZIP file in memory
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Create basic MIT App Inventor project structure

            # 1. Create youngandroidproject/project.properties
            project_properties = f"""main=appinventor.ai_test.{project_name}
name={project_name}
assets=../assets
source=../src
build=../build
"""
            zipf.writestr('youngandroidproject/project.properties', project_properties)

            # 2. Create src/appinventor/ai_test/{project_name}/Screen1.scm
            screen_scm = generate_screen_scm(project_data)
            zipf.writestr(f'src/appinventor/ai_test/{project_name}/Screen1.scm', screen_scm)

            # 3. Create src/appinventor/ai_test/{project_name}/Screen1.bky
            screen_bky = generate_screen_bky(project_data)
            zipf.writestr(f'src/appinventor/ai_test/{project_name}/Screen1.bky', screen_bky)

            # 4. Create assets folder (empty for now)
            zipf.writestr('assets/.gitkeep', '')

        zip_buffer.seek(0)
        return zip_buffer

    except Exception as e:
        logger.error(f"Error creating AIA file: {e}")
        return None

def generate_screen_scm(project_data):
    """Generate Screen1.scm file content in proper MIT App Inventor format"""
    screen_props = project_data.get('screen_properties', {})
    components = project_data.get('components', [])

    # Create components array in proper format
    components_list = []

    # Add a Notifier component for notifications
    components_list.append({
        "$Name": "Notifier1",
        "$Type": "Notifier",
        "$Version": "4" # Conservative version
    })

    # Add user-defined components with strict validation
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
                safe_props[prop_name] = prop_value

        comp_def.update(safe_props)
        components_list.append(comp_def)

    # Create the complete form structure with validation
    try:
        # Validate screen properties
        bg_color = screen_props.get('BackgroundColor', '#FFFFFF')
        if not isinstance(bg_color, str) or not bg_color.startswith('#'):
            bg_color = '#FFFFFF'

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
    components = project_data.get('components', [])

    # Start with basic XML structure
    bky_content = '''<xml xmlns="https://developers.google.com/blockly/xml">
'''

    # Add button click blocks with proper MIT App Inventor block types
    y_position = 20
    for block in blocks:
        if block.get('type') == 'when_click':
            component_name = block.get('component', 'Button1')
            message = block.get('message', 'Hello!')

            # Generate unique IDs for blocks
            event_id = f"evt_{y_position}"
            call_id = f"call_{y_position}"
            text_id = f"text_{y_position}"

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
            <field name="TEXT">{message}</field>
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

        client = get_api_client(api_name, api_key)
        if not client:
            return jsonify({'success': False, 'message': 'Failed to initialize client'})

        # Test with a simple request
        if api_name == 'gemini':
            if not GEMINI_AVAILABLE or not client:
                return jsonify({'success': False, 'message': 'Gemini AI is not available. Please install google-generativeai package.'})

            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents='Say "test successful"'
            )
            success = bool(response.text and 'test successful' in response.text.lower())
        elif api_name == 'huggingface':
            if not REQUESTS_AVAILABLE:
                return jsonify({'success': False, 'message': 'Requests library is not available. Please install requests package.'})

            # Test with a simple text generation model
            api_url = "https://api-inference.huggingface.co/models/gpt2"
            headers = {"Authorization": f"Bearer {api_key}"}

            response = requests.post(
                api_url,
                headers=headers,
                json={"inputs": "Hello", "parameters": {"max_new_tokens": 5}},
                timeout=30
            )

            success = response.status_code == 200
        else:
            return jsonify({'success': False, 'message': f'Testing not implemented for {api_name}'})

        return jsonify({'success': success, 'message': 'API key is valid' if success else 'API key test failed'})

    except Exception as e:
        logger.error(f"Error in test_api_key: {e}")
        return jsonify({'success': False, 'message': f'API key test failed: {str(e)}'})

@app.route('/api/generate', methods=['POST'])
def generate_project():
    """Generate AIA project"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')

        if not prompt:
            return jsonify({'success': False, 'message': 'Prompt is required'})

        config = load_config()
        logger.debug(f"🚀 Starting generation with prompt: {prompt[:50]}...")

        # Generate content
        project_data, error = generate_aia_content(prompt, config)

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
                        analysis['format_issues'].append(f'Error reading screen file: {str(e)}')
                
                analysis['is_valid_aia'] = len(analysis['format_issues']) == 0

        except Exception as e:
            logger.error(f"Error analyzing ZIP: {e}")
            analysis['format_issues'].append(f'Invalid ZIP file: {str(e)}')

        return jsonify({'success': True, 'analysis': analysis})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    print("🚀 Starting MIT App Inventor AIA Generator")
    print("📱 Access the app at: http://127.0.0.1:5000")
    print("🔧 Configure your API keys in the web interface")

    app.run(host='0.0.0.0', port=5000, debug=True)