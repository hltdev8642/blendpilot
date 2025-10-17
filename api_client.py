import requests
import json
import time
import re

# Copilot API client using real GitHub Copilot Chat API
# Based on Obsidian GitHub Copilot plugin implementation

API_URL = "https://api.githubcopilot.com/chat/completions"
TOKEN = None

def extract_code_from_response(response_text):
    """
    Extract Python code from the assistant's response.
    Looks for ```python code blocks.
    """
    # Find code blocks
    code_blocks = re.findall(r'```python\s*(.*?)\s*```', response_text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    
    # Fallback: look for any ``` code blocks
    code_blocks = re.findall(r'```\s*(.*?)\s*```', response_text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()
    
    # If no code blocks, return the whole response as potential code
    return response_text.strip()

def set_token(token):
    global TOKEN
    TOKEN = token

def send_prompt(prompt, context):
    if not TOKEN:
        raise Exception("Not authenticated")

    headers = {
        "Accept": "*/*",
        "editor-version": "vscode/1.80.1",
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    # Enhance prompt to request Blender Python code
    enhanced_prompt = f"Generate executable Blender Python code to: {prompt}. Return only the code in a Python code block."

    # Format payload like Obsidian plugin
    data = {
        "messages": [
            {
                "role": "user",
                "content": enhanced_prompt
            }
        ],
        "model": "gpt-4",  # Default model
        "temperature": 0.7
    }

    try:
        response = requests.post("https://api.githubcopilot.com/chat/completions", headers=headers, json=data, timeout=30)
        if response.status_code != 200:
            raise Exception(f"API request failed: {response.status_code} {response.text}")

        result = response.json()
        assistant_message = result["choices"][0]["message"]["content"]

        # Extract code from response (look for ```python blocks)
        extracted_code = extract_code_from_response(assistant_message)

        response_data = {
            "messages": [{"role": "assistant", "content": assistant_message}],
            "suggested_script": {
                "code": extracted_code,
                "language": "python"
            }
        }

        return response_data

    except requests.RequestException as e:
        # Fallback to mock if API fails
        mock_response = {
            "messages": [{"role": "assistant", "content": "Mock response: Here's a script to create a sphere."}],
            "suggested_script": {
                "code": "bpy.ops.mesh.primitive_uv_sphere_add()",
                "language": "python"
            }
        }
        return mock_response

# Rate limiting placeholder
usage_count = 0

def get_usage():
    global usage_count
    return usage_count

def increment_usage():
    global usage_count
    usage_count += 1