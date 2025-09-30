# MIT App Inventor AIA Generator - Reference Guide

This document provides a reference for common MIT App Inventor components, properties, events, and methods that can be used in prompts for the AIA Generator.

## Components

### User Interface
- `Button`: Clickable element.
- `Label`: Displays text.
- `TextBox`: Allows text input.
- `Image`: Displays images.
- `Canvas`: Provides a drawing surface.
- `Notifier`: Displays alerts and messages.

### Layout
- `HorizontalArrangement`: Arranges components horizontally.
- `VerticalArrangement`: Arranges components vertically.

## Common Properties

- `Text`: The text displayed on a Button or Label.
- `BackgroundColor`: The background color of a component (e.g., `&HFFFF0000` for red).
- `TextColor`: The color of the text (e.g., `&HFF0000` for black).
- `FontSize`: The size of the text.
- `Width`: The width of the component (e.g., `-2` for Fill Parent, `-1` for Automatic).
- `Height`: The height of the component (e.g., `-2` for Fill Parent, `-1` for Automatic).
- `Visible`: Whether the component is visible (`True`/`False`).

## Common Events

- `Click`: Triggered when a Button is clicked.
- `GotFocus`: Triggered when a TextBox gains focus.
- `LostFocus`: Triggered when a TextBox loses focus.
- `Touched`: Triggered when a Canvas is touched.
- `Dragged`: Triggered when a finger is dragged on a Canvas.

## Common Methods (Blocks)

- `ShowAlert`: Displays an alert message (on `Notifier`).
- `DrawCircle`, `DrawLine`, `DrawPoint`: Drawing methods (on `Canvas`).
- `Clear`: Clears the content of a `Canvas`.

## Example Prompts

### Adding Components
- "Add a button named Button3."
- "Add a label with the text 'Hello World'."

### Adding Functionality (Blocks)
- "When Button1 is clicked, change the screen's background color to red."
- "When Button2 is clicked, show an alert message 'Button 2 pressed'."
- "When Canvas1 is touched, draw a point at the touch location."
- "Set the text of Label1 to 'New Text' when Button3 is clicked."

### Editing Existing Projects
- "Modify the existing project: Add a button named Button4. When Button4 is clicked, change the screen's background color to green."
- "Add a new textbox. When the textbox loses focus, change its own text to uppercase."

Remember to be as specific as possible in your prompts. The AI uses the RAG system to enhance its understanding with this documentation.