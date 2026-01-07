# Agent Communication Protocol (ACP) Demo

This project demonstrates a robust, containerized ecosystem implementing the **Agent Communication Protocol (ACP)**. It features a centralized Registry, a Multi-Agent Server, and a Client, all orchestrated via Docker.

## Architecture

The system is designed with a modular, asynchronous, and hybrid architecture.

### 1. Centralized Registry (`/registry`)
The **Registry** acts as the phonebook for the ecosystem. It supports **Hybrid Registration**:
*   **Static Agents**: Agents like `math-agent` are pre-configured (hardcoded) to simulate infrastructure or system-level agents.
*   **Dynamic Agents**: Agents like `greeter-agent` automatically register themselves via the API upon startup and deregister upon shutdown.

### 2. Multi-Agent Server (`/server`)
The **Server** is a FastAPI application that hosts multiple independent agents within a single process.
*   **Modular Design**:
    *   `agents.py`: OOP-based Agent definitions (`BaseAgent`, `MathAgent`, `GreeterAgent`).
    *   `models.py`: Shared Pydantic models (ACP Envelopes, Run Status).
    *   `logic.py`: Core logic delegating execution to Agent classes.
    *   `server.py`: API endpoints and lifecycle hooks.
*   **Async Run Model**: Instead of blocking execution, the server implements an asynchronous "Run" lifecycle:
    1.  **Receive**: Accepts message -> Returns `run_id` (State: `created`).
    2.  **Process**: Background task executes logic (State: `in-progress` -> `completed`).
    3.  **Poll**: Client checks status endpoints to retrieve results.
*   **Dynamic Routing**: Agents are accessible at dedicated paths, e.g., `/acp/{agent_id}/inbox`.

### 3. Client (`/client`)
The **Client** demonstrates how to consume ACP services.
*   **ACP Library (`acp.py`)**: Reusable functions for Registry lookup, Discovery, and Envelope creation.
*   **Workflow**:
    1.  **Find**: Ask Registry for capability (e.g., "calculate").
    2.  **Discover**: Query Agent's Discovery endpoint for inbox URL.
    3.  **Execute**: Send Envelope -> Get Run ID -> Poll for Result.
*   **Persistence**: The client container remains running after execution to allow for log inspection and debugging.

---

## 🚀 Setup & Usage

### Prerequisites
*   Docker & Docker Compose

### Running the Ecosystem
1.  **Clone/Navigate** to the project root:
    ```bash
    cd c:/Users/rajan.adhikari.PDC10/Documents/projects/acp
    ```

2.  **Start Services**:
    ```bash
    docker-compose up -d --build
    ```
    This will build the `server`, `registry`, and `client` images and start the containers.

3.  **Verify Execution**:
    Check the client logs to see the communication flow in action:
    ```bash
    docker logs acp-client-1
    ```

### Expected Output
The client will perform two tasks:
1.  **Math Task**: Finds the static `math-agent` and calculates a sum.
2.  **Greeting Task**: Finds the dynamic `greeter-agent` and sends a greeting.

Logs should look like:
```text
Client starting...

Processing Action: calculate
Registry returned: math-agent at http://server:8000/acp/math-agent
Result for math-agent: 300

Processing Action: greet
Registry returned: greeter-agent at http://server:8000/acp/greeter-agent
Result for greeter-agent: Greeter says: Hello Refactored World

Client execution finished. Entering wait loop...
```

---

## 📂 Project Structure

```text
acp/
├── client/
│   ├── acp.py              # ACP Helper Library
│   ├── client.py           # Main Execution Script
│   ├── Dockerfile
│   └── requirements.txt
├── server/
│   ├── agents.py           # Agent Classes
│   ├── logic.py            # Execution Delegation Logic
│   ├── models.py           # Data Models (Envelope, RunStatus)
│   ├── server.py           # FastAPI Application
│   ├── Dockerfile
│   └── requirements.txt
├── registry/
│   ├── registry.py         # Registry Service
│   ├── Dockerfile
│   └── requirements.txt
└── docker-compose.yml      # Orchestration
```
