from fastapi import FastAPI, BackgroundTasks, HTTPException
from typing import Dict
import uuid
import requests
import asyncio

# Local Imports
from models import (
    Envelope, 
    DiscoveryResponse, 
    RunStatus, 
    RunState
)
from agents import AGENTS
from logic import (
    execute_task,
    validate_agent_exists
)

app = FastAPI()

# State
REGISTRY_URL = "http://registry:8000/agents"
MY_BASE_URL = "http://server:8000"

# Store runs in memory
runs_db: Dict[str, RunStatus] = {}

# Lifecycle

@app.on_event("startup")
async def startup_event():
    print("Server starting up...", flush=True)
    try:
        await asyncio.sleep(5) 

        # DYNAMIC REGISTRATION: 'greeter-agent'
        agent_to_register = "greeter-agent"
        print(f"Performing Dynamic Registration for: {agent_to_register}", flush=True)

        registration_data = {
            "name": agent_to_register,
            "url": f"{MY_BASE_URL}/acp/{agent_to_register}",
            "capabilities": AGENTS[agent_to_register].capabilities
        }
        resp = requests.post(REGISTRY_URL, json=registration_data)
        
        if resp.status_code == 200:
            print(f"Successfully registered {agent_to_register}", flush=True)
        else:
            print(f"Failed to register {agent_to_register}: {resp.text}", flush=True)

    except Exception as e:
        print(f"Error connecting to registry: {e}", flush=True)

@app.on_event("shutdown")
async def shutdown_event():
    print("Server shutting down. Deregistering dynamic agents...", flush=True)
    try:
        agent_to_deregister = "greeter-agent"
        url = f"{REGISTRY_URL}/{agent_to_deregister}"
        resp = requests.delete(url)
        if resp.status_code == 200:
             print(f"Successfully deregistered {agent_to_deregister}", flush=True)
        else:
             print(f"Failed to deregister {agent_to_deregister}: {resp.text}", flush=True)
    except Exception as e:
        print(f"Error deregistering: {e}", flush=True)


# Endpoints

@app.get("/acp/{agent_id}/discovery", response_model=DiscoveryResponse)
async def get_discovery(agent_id: str):
    if not validate_agent_exists(agent_id):
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")
        
    return DiscoveryResponse(
        agent_id=agent_id,
        capabilities=AGENTS[agent_id].capabilities,
        endpoints={
            "inbox": f"/acp/{agent_id}/inbox",
            "runs": f"/acp/runs" 
        }
    )

@app.post("/acp/{agent_id}/inbox")
async def process_envelope(agent_id: str, envelope: Envelope, background_tasks: BackgroundTasks):
    if not validate_agent_exists(agent_id):
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")

    print(f"[{agent_id}] Received Envelope ID: {envelope.header.id}")
    
    run_id = str(uuid.uuid4())
    run = RunStatus(run_id=run_id, state=RunState.CREATED)
    runs_db[run_id] = run

    action = envelope.payload.get("action")
    args = envelope.payload.get("args")
    
    # Pass runs_db to logic function so it can update state
    background_tasks.add_task(execute_task, runs_db, run_id, agent_id, action, args)
    
    return {
        "status": "created", 
        "run_id": run_id,
        "ref_id": envelope.header.id
    }

@app.get("/acp/runs/{run_id}", response_model=RunStatus)
async def get_run_status(run_id: str):
    if run_id not in runs_db:
        raise HTTPException(status_code=404, detail="Run not found")
    return runs_db[run_id]
