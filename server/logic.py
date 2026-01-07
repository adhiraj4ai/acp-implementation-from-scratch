import asyncio
from typing import Dict, Any, List
from models import RunStatus, RunState
from agents import AGENTS

# Logic

async def execute_task(runs_db: Dict[str, RunStatus], run_id: str, agent_id: str, action: str, args: Any):
    """
    Executes the task in the background and updates the runs_db.
    """
    print(f"Run {run_id} (Agent: {agent_id}): Starting execution for {action}", flush=True)
    
    if run_id in runs_db:
        runs_db[run_id].state = RunState.IN_PROGRESS
    
    await asyncio.sleep(2)

    result = None
    error = None
    state = RunState.COMPLETED

    try:
        if agent_id not in AGENTS:
             raise ValueError(f"Unknown Agent: {agent_id}")

        agent = AGENTS[agent_id]
        result = agent.execute(action, args)
        
    except Exception as e:
        state = RunState.FAILED
        error = str(e)
    
    if run_id in runs_db:
        runs_db[run_id].state = state
        runs_db[run_id].result = result
        runs_db[run_id].error = error
        print(f"Run {run_id}: Finished with state {state}", flush=True)

def validate_agent_exists(agent_id: str):
    return agent_id in AGENTS
