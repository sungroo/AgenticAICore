import json
from typing import Dict, Any, List
import random

# --- 1. Agent Communication Protocol (Structured Output/Input) ---

class AgentMessage:
    """Standardized message format for inter-agent communication."""
    def __init__(self, sender: str, recipient: str, content: Dict[str, Any], status: str = "PENDING"):
        self.sender = sender
        self.recipient = recipient
        self.content = content
        self.status = status
        
    def __str__(self):
        return f"[MSG from {self.sender} to {self.recipient}]: Status={self.status}, Content={self.content.keys()}"

# --- 2. Specialized Agents ---

class DataAnalystAgent:
    """
    Agent 1: Measures and retrieves operational data.
    Simulates using tools (like database connectors) to execute a task.
    """
    name = "DataAnalystAgent"
    
    def run_measurement_tool(self, query: str) -> Dict[str, float]:
        """
        Simulated tool call to fetch KPI data based on the Orchestrator's query.
        In production, this would call a SQL database or a BI API.
        """
        print(f"[{self.name}] INFO: Executing query: '{query[:20]}...'")
        
        # Simulate fetching and processing complex operational metrics
        metrics = {
            "cycle_time_days": round(random.uniform(5.0, 15.0), 2),
            "defect_rate_percent": round(random.uniform(1.0, 5.0), 2),
            "throughput_units": random.randint(800, 1200)
        }
        return metrics
        
    def process(self, message: AgentMessage) -> AgentMessage:
        """Processes the request from the Orchestrator."""
        if message.content.get("task") == "MEASURE_KPI":
            data = self.run_measurement_tool(message.content["query"])
            return AgentMessage(
                sender=self.name, 
                recipient="OptimizationAgent", 
                content={"report_data": data, "analysis_goal": message.content["analysis_goal"]},
                status="COMPLETED"
            )
        return AgentMessage(sender=self.name, recipient=message.recipient, content={"error": "Unknown task"}, status="FAILED")


class OptimizationAgent:
    """
    Agent 2: Analyzes data and recommends optimization based on Six Sigma principles.
    Simulates using an LLM to generate structured output (JSON).
    """
    name = "OptimizationAgent"
    
    def analyze_and_recommend(self, report_data: Dict[str, float], goal: str) -> Dict[str, Any]:
        """
        Simulated LLM analysis for process improvement.
        Generates a structured JSON recommendation.
        """
        print(f"[{self.name}] INFO: Analyzing data to meet goal: '{goal[:20]}...'")
        
        # Determine performance relative to the goal (e.g., target cycle time < 7.0 days)
        cycle_time = report_data["cycle_time_days"]
        defect_rate = report_data["defect_rate_percent"]
        
        recommendation_type = "Minor Adjustment"
        if cycle_time > 10.0 or defect_rate > 3.0:
            recommendation_type = "Major Re-engineering (DMAIC required)"

        recommendation = {
            "recommendation_type": recommendation_type,
            "focus_area": "Process bottlenecks in hand-offs",
            "suggested_action": f"Prioritize reducing cycle time from {cycle_time} days by focusing on the 'Review' stage.",
            "predicted_impact": f"Reduce cycle time by 20% within 4 weeks."
        }
        return recommendation

    def process(self, message: AgentMessage) -> AgentMessage:
        """Processes the request from the Data Analyst Agent."""
        report_data = message.content.get("report_data")
        analysis_goal = message.content.get("analysis_goal")
        
        if report_data and analysis_goal:
            recommendation = self.analyze_and_recommend(report_data, analysis_goal)
            return AgentMessage(
                sender=self.name, 
                recipient="Orchestrator", 
                content={"final_recommendation": recommendation}, 
                status="COMPLETED"
            )
        return AgentMessage(sender=self.name, recipient=message.recipient, content={"error": "Missing report data"}, status="FAILED")


# --- 3. Orchestration and Execution ---

class Orchestrator:
    """
    Manages the overall workflow, sets the goal, and directs messages.
    """
    def __init__(self, agents: List[Any]):
        self.agents = {agent.name: agent for agent in agents}
        self.message_queue: List[AgentMessage] = []
        self.memory: Dict[str, Any] = {} # For context sharing/learning
        
    def start_workflow(self, goal: str, initial_query: str):
        """Kicks off the autonomous optimization process."""
        print("\n\n=== ORCHESTRATOR: Starting Agentic Optimization Workflow ===")
        print(f"GOAL: {goal}")
        
        # 1. Initial Request: Orchestrator to Data Analyst Agent
        initial_message = AgentMessage(
            sender="Orchestrator",
            recipient="DataAnalystAgent",
            content={"task": "MEASURE_KPI", "query": initial_query, "analysis_goal": goal}
        )
        self.message_queue.append(initial_message)
        
        # 2. Process Messages (The Autonomous Loop)
        while self.message_queue:
            current_message = self.message_queue.pop(0)
            print(f"\nProcessing: {current_message}")
            
            recipient_agent = self.agents.get(current_message.recipient)
            
            if recipient_agent:
                response = recipient_agent.process(current_message)
                
                if response.recipient == "Orchestrator":
                    # Final result received from the optimization agent
                    print("\n\n=== ORCHESTRATOR: Workflow Completed ===")
                    print("--- FINAL RECOMMENDATION ---")
                    print(json.dumps(response.content["final_recommendation"], indent=2))
                    break
                else:
                    # Message passed to the next agent (Data Analyst -> Optimization Agent)
                    self.message_queue.append(response)
            else:
                print(f"[ERROR] Agent '{current_message.recipient}' not found.")
                
        print("\n=== ORCHESTRATOR: Workflow Shut Down ===")


if __name__ == "__main__":
    
    # Initialize the system with specialized agents
    analyst = DataAnalystAgent()
    optimizer = OptimizationAgent()
    
    manager = Orchestrator(agents=[analyst, optimizer])
    
    # Define a high-level goal for the system to achieve autonomously
    system_goal = "Reduce the average operational cycle time to below 7.0 days."
    data_query = "Fetch and aggregate cycle time, defect rate, and throughput metrics for Q4-2025."
    
    manager.start_workflow(system_goal, data_query)
