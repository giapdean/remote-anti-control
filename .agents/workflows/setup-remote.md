---
description: Set up your personalized remote control relay and build the agent EXE.
---

Welcome to the **Remote Anti-Control** setup guide. Follow these steps to prepare your own secure relay on GitHub.

### 🔌 Step 1: Install Dependencies
Run this command to ensure all required libraries are installed:
```powershell
pip install -r requirements.txt pyinstaller
```

### 🧙 Step 2: Run the Setup Wizard
// turbo
1. Run the wizard:
   ```powershell
   python.exe setup_manager.py
   ```
2. Follow the on-screen instructions to authorize GitHub and create your Gist relay.
3. Wait for the wizard to build your `remote_agent.exe`.

### 🚀 Step 3: Deploy the Agent
1. Send the generated `dist/remote_agent.exe` to Machine 2.
2. Ask them to run it once.
3. They should see a "Connection Successful" popup with their **Machine ID**.

### 🎮 Step 4: Start Controlling
Once Machine 2 is online, you can control it from your terminal:
```python
from controller import connect, list_machines

# List all available machines
list_machines()

# Connect to a machine
ctrl = connect("MACHIEN-ID-HERE")
ctrl.take_screenshot("preview.png")
ctrl.click(500, 300)
```

---
> [!TIP]
> Always use `list_machines()` to verify the machine's online status before sending commands.
