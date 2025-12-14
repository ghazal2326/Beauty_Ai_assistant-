from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import asyncio
import json

from llm.llm_manager import llm_manager
from rag.vector_retriever import VectorRetriever
from mcp.mcp_manager import MCPManager

class AgentType(Enum):
    BEAUTY_EXPERT = "beauty_expert"
    SKIN_ANALYZER = "skin_analyzer"
    RECOMMENDER = "recommender"
    INGREDIENT_ANALYST = "ingredient_analyst"
    ROUTINE_PLANNER = "routine_planner"

@dataclass
class AgentTask:
    agent_type: AgentType
    query: str
    context: Dict[str, Any]
    priority: int = 1

class AgentOrchestrator:
    """
    Orchestrates multiple agents to handle complex beauty queries
    
    LLM CALL FLOW:
    1. Query Classification → LLM Call
    2. Task Decomposition → LLM Call  
    3. Agent Routing → LLM Call
    4. Agent Execution → Multiple LLM Calls
    5. Result Synthesis → LLM Call
    """
    
    def __init__(self, retriever: VectorRetriever, mcp_manager: MCPManager):
        self.retriever = retriever
        self.mcp_manager = mcp_manager
        self.agents = {}
        self._init_agents()
    
    def _init_agents(self):
        """Initialize all agents"""
        from agents.beauty_expert import BeautyExpert
        from agents.skin_analyzer import SkinAnalyzer
        from agents.recommender import Recommender
        from agents.ingredient_analyst import IngredientAnalyst
        from agents.routine_planner import RoutinePlanner
        
        self.agents = {
            AgentType.BEAUTY_EXPERT: BeautyExpert(llm_manager, self.retriever),
            AgentType.SKIN_ANALYZER: SkinAnalyzer(llm_manager, self.mcp_manager),
            AgentType.RECOMMENDER: Recommender(llm_manager, self.retriever),
            AgentType.INGREDIENT_ANALYST: IngredientAnalyst(llm_manager, self.mcp_manager),
            AgentType.ROUTINE_PLANNER: RoutinePlanner(llm_manager, self.retriever)
        }
    
    async def process_query(self, query: str, user_context: Dict = None) -> Dict[str, Any]:
        """
        Main orchestration method
        
        Returns: {
            "response": str,
            "agent_used": str,
            "steps": List[str],
            "cost": float,
            "latency": float,
            "debug_info": Dict
        }
        """
        start_time = asyncio.get_event_loop().time()
        
        # Step 1: Query Classification (LLM Call #1)
        classification = await self._classify_query(query)
        
        # Step 2: Context Enrichment (RAG)
        context = await self._enrich_context(query, classification)
        
        # Step 3: Task Decomposition (LLM Call #2 if complex)
        tasks = await self._decompose_task(query, classification, context)
        
        # Step 4: Execute Agents
        agent_results = []
        for task in tasks:
            result = await self._execute_agent(task)
            agent_results.append(result)
        
        # Step 5: Synthesize Results (LLM Call #N)
        final_response = await self._synthesize_results(query, agent_results, user_context)
        
        # Step 6: Generate Follow-up (Optional LLM Call)
        follow_up = await self._generate_followup(final_response, user_context)
        
        latency = asyncio.get_event_loop().time() - start_time
        
        return {
            "response": final_response,
            "follow_up": follow_up,
            "agent_used": [task.agent_type.value for task in tasks],
            "steps": classification.get("steps", []),
            "total_cost": llm_manager.total_cost,
            "total_latency": latency,
            "debug_info": {
                "classification": classification,
                "tasks": [t.__dict__ for t in tasks],
                "agent_results": agent_results
            }
        }
    
    async def _classify_query(self, query: str) -> Dict:
        """LLM Call #1: Classify the query type"""
        classification_prompt = f"""
        Classify this beauty/skincare query:
        
        Query: {query}
        
        Determine:
        1. Query type (product_recommendation, skin_analysis, ingredient_check, routine_advice, general_info)
        2. Complexity (simple, moderate, complex)
        3. Required expertise (dermatologist, beautician, cosmetic_chemist, general)
        4. Urgency (low, medium, high)
        5. Follow-up needed (yes/no)
        
        Respond in JSON format:
        {{
            "query_type": str,
            "complexity": str,
            "required_expertise": str,
            "urgency": str,
            "follow_up_needed": bool,
            "steps": List[str]
        }}
        """
        
        result = await llm_manager.generate(
            prompt=classification_prompt,
            system_prompt="You are a query classifier for beauty AI.",
            provider="openai",
            model="gpt-3.5-turbo"
        )
        
        return json.loads(result["content"])
    
    async def _enrich_context(self, query: str, classification: Dict) -> Dict:
        """Enrich context using RAG"""
        # Retrieve relevant information
        search_results = self.retriever.search(
            query=query,
            n_results=settings.TOP_K_RESULTS,
            filters={"type": classification.get("query_type", "general_info")}
        )
        
        # LLM Call to summarize context
        if search_results:
            context_text = "\n".join([r["content"] for r in search_results])
            summary_prompt = f"""
            Summarize this beauty knowledge for context:
            
            {context_text}
            
            Extract key facts relevant to: {query}
            """
            
            summary_result = await llm_manager.generate(
                prompt=summary_prompt,
                system_prompt="Extract key beauty information from context.",
                provider="openai",
                model="gpt-3.5-turbo"
            )
            
            return {
                "search_results": search_results,
                "summary": summary_result["content"],
                "sources": [r["metadata"] for r in search_results]
            }
        
        return {"search_results": [], "summary": "", "sources": []}
    
    async def _decompose_task(self, query: str, classification: Dict, context: Dict) -> List[AgentTask]:
        """LLM Call #2: Decompose complex tasks"""
        if classification["complexity"] == "simple":
            # Simple query - single agent
            agent_type = self._map_query_to_agent(classification["query_type"])
            return [AgentTask(agent_type=agent_type, query=query, context=context)]
        else:
            # Complex query - decomposition needed
            decomposition_prompt = f"""
            Decompose this complex beauty query into sub-tasks:
            
            Query: {query}
            Query Type: {classification['query_type']}
            Complexity: {classification['complexity']}
            
            Available Agents:
            1. beauty_expert - General beauty advice, dermatology questions
            2. skin_analyzer - Skin type analysis, condition diagnosis
            3. recommender - Product recommendations, brand suggestions
            4. ingredient_analyst - Ingredient analysis, compatibility checks
            5. routine_planner - Skincare routine creation, regimen planning
            
            Break down into 1-3 sub-tasks, each assigned to the most appropriate agent.
            
            Respond in JSON format:
            {{
                "sub_tasks": [
                    {{
                        "description": str,
                        "agent": str,
                        "priority": int,
                        "expected_output": str
                    }}
                ]
            }}
            """
            
            result = await llm_manager.generate(
                prompt=decomposition_prompt,
                system_prompt="You are a task decomposer for beauty AI.",
                provider="openai",
                model="gpt-4"
            )
            
            decomposition = json.loads(result["content"])
            
            tasks = []
            for subtask in decomposition["sub_tasks"]:
                agent_type = AgentType(subtask["agent"])
                task = AgentTask(
                    agent_type=agent_type,
                    query=subtask["description"],
                    context=context,
                    priority=subtask["priority"]
                )
                tasks.append(task)
            
            return tasks
    
    async def _execute_agent(self, task: AgentTask) -> Dict:
        """Execute agent for a specific task"""
        agent = self.agents[task.agent_type]
        
        # Execute agent
        result = await agent.execute(
            query=task.query,
            context=task.context
        )
        
        return {
            "agent": task.agent_type.value,
            "task": task.query,
            "result": result,
            "cost": llm_manager.total_cost  # Track cost per agent
        }
    
    async def _synthesize_results(self, query: str, agent_results: List[Dict], user_context: Dict = None) -> str:
        """LLM Call #N: Synthesize results from multiple agents"""
        if len(agent_results) == 1:
            # Single agent result
            return agent_results[0]["result"]["response"]
        
        # Multiple agents - need synthesis
        synthesis_prompt = f"""
        Synthesize results from multiple beauty AI agents:
        
        Original Query: {query}
        
        User Context (if available):
        {json.dumps(user_context, indent=2) if user_context else "No user context"}
        
        Agent Results:
        {json.dumps(agent_results, indent=2)}
        
        Create a comprehensive, coherent response that integrates all agent findings.
        Structure the response clearly and provide actionable advice.
        """
        
        result = await llm_manager.generate(
            prompt=synthesis_prompt,
            system_prompt="You synthesize beauty advice from multiple expert agents.",
            provider="openai",
            model="gpt-4"
        )
        
        return result["content"]
    
    async def _generate_followup(self, response: str, user_context: Dict = None) -> List[str]:
        """Optional LLM Call: Generate follow-up questions"""
        followup_prompt = f"""
        Based on this beauty advice response, generate 2-3 relevant follow-up questions:
        
        Response: {response}
        
        User Context: {json.dumps(user_context, indent=2) if user_context else "No context"}
        
        Generate questions that:
        1. Seek clarification if needed
        2. Explore related topics
        3. Help personalize advice further
        
        Respond in JSON format:
        {{
            "follow_up_questions": List[str]
        }}
        """
        
        result = await llm_manager.generate(
            prompt=followup_prompt,
            system_prompt="Generate helpful follow-up questions for beauty conversations.",
            provider="openai",
            model="gpt-3.5-turbo"
        )
        
        try:
            followup_data = json.loads(result["content"])
            return followup_data.get("follow_up_questions", [])
        except:
            return []
    
    def _map_query_to_agent(self, query_type: str) -> AgentType:
        """Map query type to appropriate agent"""
        mapping = {
            "product_recommendation": AgentType.RECOMMENDER,
            "skin_analysis": AgentType.SKIN_ANALYZER,
            "ingredient_check": AgentType.INGREDIENT_ANALYST,
            "routine_advice": AgentType.ROUTINE_PLANNER,
            "general_info": AgentType.BEAUTY_EXPERT
        }
        return mapping.get(query_type, AgentType.BEAUTY_EXPERT)