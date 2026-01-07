import requests
import time
import sys
from acp import (
    find_agent_for_capability,
    get_discovery,
    create_envelope
)

def process_instruction(action: str, args: str, my_id: str, server_root: str):
    print(f"\nProcessing Action: {action}", flush=True)

    # Registry Lookup
    agent_match = find_agent_for_capability(action)
    if not agent_match:
        print(f"Skipping {action} - no agent found.", flush=True)
        return
    
    target_url_base = agent_match["url"]
    target_agent_id = agent_match["name"]
    print(f"Registry returned: {target_agent_id} at {target_url_base}", flush=True)

    # Discovery
    agent_info = get_discovery(target_url_base)
    if not agent_info:
        return

    inbox_path = agent_info["endpoints"]["inbox"]
    target_inbox_url = f"{server_root}{inbox_path}"
    
    # Send Envelope
    envelope = create_envelope(my_id, target_agent_id, action, args)
    
    try:
        response = requests.post(target_inbox_url, json=envelope)
        resp_data = response.json()
        run_id = resp_data.get("run_id")
        
        if not run_id:
            print("No run_id returned.", flush=True)
            return

        # Polling
        run_url = f"{server_root}/acp/runs/{run_id}"
        
        while True:
            status_resp = requests.get(run_url)
            status_data = status_resp.json()
            state = status_data.get("state")
            
            if state in ["completed", "failed"]:
                print(f"Result for {target_agent_id}: {status_data['result']}", flush=True)
                break
            time.sleep(0.5)

    except Exception as e:
        print(f"Error: {e}", flush=True)

def run_client():
    print("Client starting...", flush=True)
    time.sleep(10) 

    my_id = "client-agent-1"
    server_root = "http://server:8000"

    instructions = [
        {"action": "calculate", "args": "100 + 200"},
        {"action": "greet", "args": "Refactored World"}
    ]

    for instr in instructions:
        process_instruction(instr["action"], instr["args"], my_id, server_root)

    print("Client execution finished. Entering wait loop...", flush=True)
    while True:
        time.sleep(60)

if __name__ == "__main__":
    run_client()
