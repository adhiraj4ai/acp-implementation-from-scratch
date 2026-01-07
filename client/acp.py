import requests
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

REGISTRY_URL = "http://registry:8000/agents"

def find_agent_for_capability(capability: str) -> Optional[Dict[str, Any]]:
    """Query the Registry for an agent with the given capability."""
    try:
        resp = requests.get(REGISTRY_URL, params={"capability": capability})
        resp.raise_for_status()
        data = resp.json()
        agents = data.get("agents", [])
        if agents:
            return agents[0]
        else:
            return None
    except Exception as e:
        print(f"Registry lookup failed: {e}", flush=True)
        return None

def get_discovery(base_url: str) -> Optional[Dict[str, Any]]:
    """Perform ACP Discovery on a given Agent Base URL."""
    try:
        if base_url.endswith("/"):
            base_url = base_url[:-1]
            
        url = f"{base_url}/discovery"
        resp = requests.get(url)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Discovery failed at {url}: {e}", flush=True)
        return None

def create_envelope(sender: str, recipient: str, action: str, args: Any) -> Dict[str, Any]:
    """Create a standardized ACP Envelope."""
    return {
        "header": {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "sender": sender,
            "recipient": recipient,
            "message_type": "instruction"
        },
        "payload": {
            "action": action,
            "args": args
        }
    }
