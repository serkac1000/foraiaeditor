#!/usr/bin/env python3
import ast
import sys

try:
    with open('app.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Try to parse the file
    ast.parse(content)
    print("✅ Syntax is valid!")
    
except SyntaxError as e:
    print(f"❌ Syntax Error:")
    print(f"Line {e.lineno}: {e.text}")
    print(f"Error: {e.msg}")
    
    # Let's find the actual issue by checking around that line
    lines = content.split('\n')
    start = max(0, e.lineno - 10)
    end = min(len(lines), e.lineno + 10)
    
    print(f"\nContext around line {e.lineno}:")
    for i in range(start, end):
        marker = ">>> " if i == e.lineno - 1 else "    "
        print(f"{marker}{i+1:3d}: {lines[i]}")
        
except Exception as e:
    print(f"❌ Other error: {e}")