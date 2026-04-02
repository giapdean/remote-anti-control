# 🛡️ Remote Anti-Control (Antigravity-Native)

A secure, zero-config remote desktop agent for Antigravity developers. Control any machine remotely using a private GitHub Gist as a relay.

## 🚀 Features
- **Zero Config for Agent:** Just run the EXE, no Python or complex setup on the target machine.
- **Antigravity Integrated:** Native workflow support for Antigravity.
- **Persistent Connection:** Auto-reconnect and auto-startup via Windows Registry.
- **Secure Relay:** Uses your own private GitHub Gist to report tunnel URLs. No third-party servers (except Cloudflare & GitHub).
- **Full Control:** Screenshot, Click, Type, and Keyboard commands.

## 🛠️ Setup (Manager/User 1)
If you are using Antigravity, simply run:
```powershell
/setup-remote
```

### Manual Setup
1. Clone this repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the setup wizard: `python setup_manager.py`
4. Follow the instructions to create your GitHub relay and build the Agent EXE.

## 🖱️ Usage
After the agent is running on Machine 2, use the controller:

```python
from controller import connect, list_machines

# Find your machine ID
list_machines()

# Connect and control
ctrl = connect("your-machine-id")
print(ctrl.get_info())
ctrl.take_screenshot("remote.png")
```

## 🔒 Security
- This tool uses Cloudflare Tunnels to bypass NAT without opening ports.
- Only people with access to your private GitHub Gist link/Token can see the tunnel URLs.
- **Keep your `.env` file secret.**

---
Created with ❤️ for the Antigravity community.
