import requests
import time
import webbrowser
import keyring
import json

# GitHub OAuth Device Flow for Copilot
GITHUB_DEVICE_CODE_URL = "https://github.com/login/device/code"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
COPILOT_TOKEN_URL = "https://api.github.com/copilot_internal/v2/token"
CLIENT_ID = "Iv1.b507a08c87ecfe98"  # Copilot client ID
SCOPES = "read:user"  # Scope for device flow

def authenticate():
    # Step 1: Request device code
    data = {
        "client_id": CLIENT_ID,
        "scope": SCOPES
    }
    headers = {
        "Content-Type": "application/json",
        "accept": "application/json",
        "editor-version": "Neovim/0.6.1",
        "editor-plugin-version": "copilot.vim/1.16.0",
        "user-agent": "GithubCopilot/1.155.0",
        "accept-encoding": "gzip, deflate, br",
    }
    response = requests.post(GITHUB_DEVICE_CODE_URL, json=data, headers=headers)
    if response.status_code != 200:
        raise Exception(f"Failed to get device code: {response.text}")

    device_data = response.json()
    device_code = device_data["device_code"]
    user_code = device_data["user_code"]
    verification_uri = device_data["verification_uri"]
    interval = device_data.get("interval", 5)

    print(f"Go to {verification_uri} and enter code: {user_code}")
    webbrowser.open(verification_uri)

    # Step 2: Poll for PAT
    pat_data = None
    while True:
        pat_response = requests.post(GITHUB_TOKEN_URL, json={
            "client_id": CLIENT_ID,
            "device_code": device_code,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"
        }, headers=headers)
        pat_data = pat_response.json()
        if "access_token" in pat_data:
            pat = pat_data["access_token"]
            break
        elif pat_data.get("error") == "authorization_pending":
            time.sleep(interval)
        else:
            raise Exception(f"Authentication failed: {pat_data.get('error_description', pat_data)}")

    # Step 3: Get Copilot token using PAT
    token_headers = {
        "authorization": f"token {pat}",
        "editor-version": "Neovim/0.6.1",
        "editor-plugin-version": "copilot.vim/1.16.0",
        "user-agent": "GithubCopilot/1.155.0",
    }
    token_response = requests.get(COPILOT_TOKEN_URL, headers=token_headers)
    if token_response.status_code != 200:
        raise Exception(f"Failed to get Copilot token: {token_response.text}")

    copilot_data = token_response.json()
    copilot_token = copilot_data["token"]

    # Store securely
    keyring.set_password("blendpilot_copilot", "github_token", copilot_token)
    return copilot_token

def get_token():
    return keyring.get_password("blendpilot_copilot", "github_token")

def logout():
    keyring.delete_password("blendpilot_copilot", "github_token")

# Note: For Copilot, scopes might need to be adjusted, but since API is not public, this is placeholder.