# MIT App Inventor AIA Generator

## Overview

This is a web-based application that generates MIT App Inventor AIA project files using AI. Users can input natural language prompts to create mobile app projects that are directly compatible with MIT App Inventor. The system supports multiple AI APIs (Gemini, OpenAI, Hugging Face, Groq) and includes features like RAG enhancement using MIT App Inventor documentation, project editing capabilities, and instant AIA file downloads.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

**September 30, 2025 - Replit Environment Setup & Image Upload Feature**
- Fixed critical syntax error in `app.py` escape_xml function (HTML entities were malformed)
- Removed hardcoded API keys from `config.json` for security
- Updated `.gitignore` to protect sensitive configuration files and added Python-specific patterns
- Created `main.py` entry point for Gunicorn WSGI server
- Configured Flask workflow to run on port 5000 with webview output
- Configured deployment settings for autoscale deployment target
- **Added image upload feature**: Users can now upload design images with button layouts, and the AI will recognize and build the design from the image
- Updated `/api/generate` endpoint to handle multipart form data with image uploads
- Enhanced frontend with image upload field and improved user feedback
- Verified application runs successfully with all AI services available (Gemini AI, Requests, RAG system with 29 documentation entries)

## System Architecture

### Frontend Architecture
- **Web Framework**: Flask-based web application serving HTML templates
- **UI Framework**: Bootstrap 5.1.3 for responsive design and components
- **Styling**: Custom CSS with gradient backgrounds and hover effects
- **Icons**: Font Awesome 6.0.0 for consistent iconography
- **User Interface**: Single-page application with form-based input and real-time status indicators

### Backend Architecture
- **Web Framework**: Flask application with RESTful API endpoints
- **Configuration Management**: JSON-based configuration system with file persistence
- **AI Integration**: Multiple AI service providers with configurable selection
- **File Processing**: ZIP file generation for AIA project creation
- **Logging**: Python logging module for debugging and monitoring

### AI Service Integration
- **Multi-Provider Support**: Gemini (primary), OpenAI, Hugging Face, and Groq APIs
- **RAG Enhancement**: Retrieval-Augmented Generation using MIT App Inventor documentation
- **Model Selection**: Configurable model selection per AI provider
- **Fallback Strategy**: Multiple API options for reliability

### Data Storage
- **Configuration Storage**: Local JSON file for API keys and settings
- **Session Management**: Flask session handling with configurable secret key
- **File Generation**: In-memory ZIP file creation for AIA downloads
- **Asset Management**: Support for image uploads and integration into projects

### Security Architecture
- **API Key Management**: Secure storage in configuration files
- **Environment Variables**: Support for environment-based configuration
- **Session Security**: Configurable session secret with production warnings

## External Dependencies

### AI Services
- **Google Generative AI (Gemini)**: Primary AI service for project generation
- **OpenAI API**: Alternative AI service option
- **Hugging Face API**: Additional AI service integration
- **Groq API**: Optional AI service provider

### Python Libraries
- **Flask**: Web framework for application structure
- **google-generativeai**: Google's AI service integration
- **requests**: HTTP client for external API calls
- **openai**: OpenAI service integration

### Frontend Dependencies
- **Bootstrap 5.1.3**: CSS framework via CDN
- **Font Awesome 6.0.0**: Icon library via CDN

### Development Tools
- **Python Logging**: Built-in logging for debugging
- **JSON**: Configuration and data serialization
- **Base64**: File encoding for downloads
- **ZipFile**: AIA project file generation