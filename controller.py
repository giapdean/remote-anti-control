import requests
import os
import json
import threading
import time

MACHINES_FILE = "machines.json"

def _load_env():
    gist_id, token = "", ""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("GIST_ID="): gist_id = line.strip().split("=", 1)[1]
                if line.startswith("GITHUB_TOKEN="): token = line.strip().split("=", 1)[1]
    return gist_id, token

GIST_ID, GITHUB_TOKEN = _load_env()

class MachineManager:
    def __init__(self):
        self.machines = {}
        self.load()
    
    def load(self):
        if os.path.exists(MACHINES_FILE):
            try:
                with open(MACHINES_FILE, "r", encoding="utf-8") as f:
                    self.machines = json.load(f)
            except: self.machines = {}
    
    def save(self):
        try:
            with open(MACHINES_FILE, "w", encoding="utf-8") as f:
                json.dump(self.machines, f, indent=2, ensure_ascii=False)
        except: pass
    
    def update(self, agent_id, url):
        self.machines[agent_id] = {
            "url": url,
            "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.save()
        print(f"[MANAGER] Updated {agent_id} -> {url}")
    
    def get_url(self, agent_id):
        if agent_id in self.machines:
            return self.machines[agent_id]["url"]
        return None

class GistWatcher:
    def __init__(self, manager):
        self.manager = manager
        self.running = False
    
    def fetch_all(self):
        if not GITHUB_TOKEN or not GIST_ID: return {}
        try:
            headers = {
                "Authorization": f"token {GITHUB_TOKEN}",
                "Accept": "application/vnd.github.v3+json"
            }
            r = requests.get(f"https://api.github.com/gists/{GIST_ID}", headers=headers, timeout=10)
            if r.status_code == 200:
                content = r.json()["files"]["tunnel_urls.json"]["content"]
                data = json.loads(content)
                for agent_id, info in data.items():
                    url = info.get("url", "")
                    if url: self.manager.update(agent_id, url)
                return data
        except: pass
        return {}
    
    def fetch_one(self, agent_id):
        data = self.fetch_all()
        if agent_id in data: return data[agent_id].get("url")
        return None
    
    def start_watching(self, interval=30):
        self.running = True
        threading.Thread(target=self._watch_loop, args=(interval,), daemon=True).start()
    
    def _watch_loop(self, interval):
        while self.running:
            time.sleep(interval)
            self.fetch_all()

class RemoteController:
    def __init__(self, agent_id=None, manager=None):
        self.agent_id = agent_id
        self.manager = manager
    
    def _get_url(self):
        if self.agent_id and self.manager:
            url = self.manager.get_url(self.agent_id)
            if url: return url.rstrip('/')
        raise Exception("No active tunnel URL found. Is the agent running?")

    def get_info(self):
        try: return requests.get(f"{self._get_url()}/info", timeout=10).json()
        except Exception as e: return {"error": str(e)}

    def take_screenshot(self, save_path="remote_screen.png"):
        try:
            r = requests.get(f"{self._get_url()}/screenshot", timeout=15)
            if r.status_code == 200:
                with open(save_path, "wb") as f: f.write(r.content)
                return os.path.abspath(save_path)
            return f"Error: {r.status_code}"
        except Exception as e: return f"Error: {str(e)}"

    def click(self, x, y):
        try: return requests.post(f"{self._get_url()}/click", json={"x": x, "y": y}, timeout=10).json()
        except Exception as e: return {"error": str(e)}

    def type_text(self, text):
        try: return requests.post(f"{self._get_url()}/type", json={"text": text}, timeout=10).json()
        except Exception as e: return {"error": str(e)}

    def press_key(self, key):
        try: return requests.post(f"{self._get_url()}/press", json={"key": key}, timeout=10).json()
        except Exception as e: return {"error": str(e)}

def connect(agent_id):
    manager = MachineManager()
    watcher = GistWatcher(manager)
    
    saved_url = manager.get_url(agent_id)
    if saved_url:
        try:
            r = requests.get(f"{saved_url}/info", timeout=5)
            if r.status_code == 200:
                watcher.start_watching()
                return RemoteController(agent_id=agent_id, manager=manager)
        except: pass
    
    url = watcher.fetch_one(agent_id)
    watcher.start_watching()
    return RemoteController(agent_id=agent_id, manager=manager)

def list_machines():
    manager = MachineManager()
    watcher = GistWatcher(manager)
    data = watcher.fetch_all()
    print("\n--- Remote Machines ---")
    for aid, info in data.items():
        print(f"ID: {aid} | Host: {info.get('hostname')} | URL: {info.get('url')}")
    return data
