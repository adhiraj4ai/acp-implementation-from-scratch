from typing import List, Any, Dict, Optional
from abc import ABC, abstractmethod

class BaseAgent(ABC):
    def __init__(self, agent_id: str):
        self.agent_id = agent_id

    @property
    @abstractmethod
    def capabilities(self) -> List[str]:
        pass

    @abstractmethod
    def execute(self, action: str, args: Any) -> Optional[Any]:
        pass

class MathAgent(BaseAgent):
    def __init__(self):
        super().__init__("math-agent")

    @property
    def capabilities(self) -> List[str]:
        return ["calculate"]

    def execute(self, action: str, args: Any) -> Optional[Any]:
        if action == "calculate":
            return str(eval(str(args)))
        raise ValueError(f"Capability '{action}' not supported by {self.agent_id}")

class GreeterAgent(BaseAgent):
    def __init__(self):
        super().__init__("greeter-agent")

    @property
    def capabilities(self) -> List[str]:
        return ["greet", "goodbye"]

    def execute(self, action: str, args: Any) -> Optional[Any]:
        if action == "greet":
            return f"Greeter says: Hello {args}"
        elif action == "goodbye":
            return f"Greeter says: Goodbye {args}"
        raise ValueError(f"Capability '{action}' not supported by {self.agent_id}")

# Registry of instantiated agents
AGENTS: Dict[str, BaseAgent] = {
    "math-agent": MathAgent(),
    "greeter-agent": GreeterAgent()
}
