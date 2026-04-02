import requests
import time
import os
import json
import base64
import subprocess
import sys

# === CONFIG ===
# You can get these IDs by creating a new OAuth App on GitHub
# But for simplicity, we use common defaults or instructions
CLIENT_ID = "Iv23li12345678" # Example CID for GitHub (Note: Real one needed for actual app)
# However, since I cannot create a real OAuth app here, I will guide the user to 
# create a Personal Access Token (PAT) as it's the most reliable way for now.

print("="*60)
print("  Antigravity Remote Support - Manager Setup Wizard")
print("="*60)

def setup():
    env_path = ".env"
    if os.path.exists(env_path):
        print("[INFO] .env already exists. Loading...")
    
    # 1. Get Token
    print("\nSTEP 1: GitHub Authentication")
    print("Please go to https://github.com/settings/tokens")
    print("Create a New Token (classic) with 'gist' scope.")
    token = input("Enter your GitHub Token: ").strip()
    
    # 2. Create Gist
    print("\nSTEP 2: Creating Remote Relay (GitHub Gist)...")
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    gist_data = {
        "description": "Antigravity Remote Agent Relay",
        "public": False,
        "files": {
            "tunnel_urls.json": {
                "content": "{}"
            }
        }
    }
    r = requests.post("https://api.github.com/gists", headers=headers, json=gist_data)
    if r.status_code == 201:
        gist_id = r.json()["id"]
        print(f"[SUCCESS] Remote Relay created! ID: {gist_id}")
    else:
        print(f"[ERROR] Failed to create Gist: {r.status_code}")
        print(r.text)
        return

    # 3. Save to .env
    with open(".env", "w") as f:
        f.write(f"GITHUB_TOKEN={token}\n")
        f.write(f"GIST_ID={gist_id}\n")
    print("[INFO] .env file saved.")

    # 4. Create config.json for Agent
    cfg = {
        "gist_id": gist_id,
        "token_b64": base64.b64encode(token.encode()).decode()
    }
    with open("config.json", "w") as f:
        json.dump(cfg, f, indent=2)
    print("[INFO] config.json generated for agent build.")

    # 5. Build EXE
    print("\nSTEP 3: Building Personalized Agent EXE...")
    print("This will take a minute...")
    try:
        # Check if pyinstaller is available
        subprocess.run(["pyinstaller", "--version"], check=True, capture_output=True)
        
        cmd = [
            "pyinstaller",
            "--onefile",
            "--noconsole",
            "--name", "remote_agent",
            "--add-data", "config.json;.",
            "agent_src.py"
        ]
        subprocess.run(cmd, check=True)
        print("\n" + "="*60)
        print("  SUCCESS! Your personalized agent is ready.")
        print(f"  Location: {os.path.abspath('dist/remote_agent.exe')}")
        print("  Send this file to the machine you want to control.")
        print("="*60)
    except Exception as e:
        print(f"\n[ERROR] Build failed: {e}")
        print("Make sure you have pyinstaller installed: pip install pyinstaller")

if __name__ == "__main__":
    setup()
