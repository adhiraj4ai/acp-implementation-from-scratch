from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional

app = FastAPI()

# Models
class AgentRegistration(BaseModel):
    name: str
    url: str
    capabilities: List[str]

# Static Registration: math-agent
registry_db: Dict[str, AgentRegistration] = {
    "math-agent": AgentRegistration(
        name="math-agent",
        url="http://server:8000/acp/math-agent",
        capabilities=["calculate"]
    )
}

# Endpoints

@app.post("/agents")
async def register_agent(agent: AgentRegistration):
    registry_db[agent.name] = agent
    print(f"Registered agent: {agent.name} at {agent.url}", flush=True)
    return {"status": "registered", "agent_name": agent.name}

@app.get("/agents")
async def find_agents(capability: str = None):
    results = []
    if capability:
        for agent in registry_db.values():
            if capability in agent.capabilities:
                results.append(agent)
    else:
        results = list(registry_db.values())
    
    return {"agents": results}

@app.get("/agents/{name}")
async def get_agent(name: str):
    if name not in registry_db:
        raise HTTPException(status_code=404, detail="Agent not found")
    return registry_db[name]

@app.delete("/agents/{name}")
async def deregister_agent(name: str):
    if name in registry_db:
        if name == "math-agent":
             print(f"Warning: Attempt to deregister static agent {name}", flush=True)
        
        del registry_db[name]
        print(f"Deregistered agent: {name}", flush=True)
        return {"status": "deregistered", "agent_name": name}
    else:
        return {"status": "not_found", "agent_name": name}
