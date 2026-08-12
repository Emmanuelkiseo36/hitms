# HITMS Monitoring Agent

Lightweight Python agent for Windows (also works on Linux/macOS for development).

## Install

```powershell
cd hitms\agent
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
```

## Enroll

1. In HITMS web UI, go to **Agents → Generate Enrollment Token**
2. Run:

```powershell
$env:HITMS_SERVER_URL="http://localhost:8001/api/v1"
python main.py enroll --token YOUR_ENROLLMENT_TOKEN
```

3. In HITMS, go to **Pending Agents** and approve the agent (assign device type/department)
4. Run the agent:

```powershell
python main.py run --interval 60
```

## Commands

| Command | Description |
|---------|-------------|
| `enroll --token TOKEN` | Register with enrollment token |
| `status` | Check approval/monitoring status |
| `run --interval 60` | Send heartbeat + metrics every N seconds |

## Configuration

Stored in `%USERPROFILE%\.hitms-agent\config.json` (Windows).

Environment variables:
- `HITMS_SERVER_URL` — API base URL (default: `http://localhost:8001/api/v1`)
- `HITMS_AGENT_CONFIG_DIR` — Config directory override

## Security

- Each agent receives a unique credential at enrollment
- Credentials stored locally in config file — protect file permissions
- Agent must be approved by administrator before monitoring begins
- Use HTTPS in production
