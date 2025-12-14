import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from loguru import logger
import time
import json

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from langchain.callbacks import get_openai_callback

from config import settings

@dataclass
class LLMCall:
    """Track individual LLM call"""
    provider: str
    model: str
    prompt: str
    response: str
    tokens_used: int
    cost: float
    latency: float
    timestamp: float

class LLMManager:
    """Centralized LLM Management with comprehensive tracking"""
    
    def __init__(self):
        self.clients = {}
        self.call_history: List[LLMCall] = []
        self.total_cost = 0.0
        self.total_tokens = 0
        
        self._init_clients()
    
    def _init_clients(self):
        """Initialize all LLM clients"""
        # OpenAI
        if settings.OPENAI_API_KEY:
            self.clients["openai"] = {
                "gpt-4": ChatOpenAI(
                    model="gpt-4",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.OPENAI_API_KEY
                ),
                "gpt-4-turbo": ChatOpenAI(
                    model="gpt-4-turbo-preview",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.OPENAI_API_KEY
                ),
                "gpt-3.5-turbo": ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.OPENAI_API_KEY
                )
            }
        
        # Anthropic
        if settings.ANTHROPIC_API_KEY:
            self.clients["anthropic"] = {
                "claude-3-opus": ChatAnthropic(
                    model="claude-3-opus-20240229",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.ANTHROPIC_API_KEY
                ),
                "claude-3-sonnet": ChatAnthropic(
                    model="claude-3-sonnet-20240229",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.ANTHROPIC_API_KEY
                ),
                "claude-3-haiku": ChatAnthropic(
                    model="claude-3-haiku-20240307",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    api_key=settings.ANTHROPIC_API_KEY
                )
            }
        
        # Google Gemini
        if settings.GEMINI_API_KEY:
            self.clients["google"] = {
                "gemini-pro": ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    google_api_key=settings.GEMINI_API_KEY
                )
            }
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Main LLM call method with comprehensive tracking
        
        Returns: {
            "content": str,
            "provider": str,
            "model": str,
            "tokens_used": int,
            "cost": float,
            "latency": float,
            "full_response": Any
        }
        """
        start_time = time.time()
        
        # Determine provider and model
        provider = provider or settings.DEFAULT_LLM_PROVIDER
        model = model or settings.DEFAULT_LLM_MODEL
        
        # Get the client
        client = self._get_client(provider, model)
        if not client:
            raise ValueError(f"LLM client not found for {provider}/{model}")
        
        # Prepare messages
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        
        try:
            # Make LLM call
            with get_openai_callback() as cb:
                response = await client.ainvoke(messages)
                tokens_used = cb.total_tokens
                cost = self._calculate_cost(provider, model, cb)
            
            latency = time.time() - start_time
            
            # Track the call
            llm_call = LLMCall(
                provider=provider,
                model=model,
                prompt=prompt,
                response=response.content,
                tokens_used=tokens_used,
                cost=cost,
                latency=latency,
                timestamp=start_time
            )
            self.call_history.append(llm_call)
            self.total_cost += cost
            self.total_tokens += tokens_used
            
            logger.info(f"LLM Call: {provider}/{model} | Tokens: {tokens_used} | Cost: ${cost:.6f} | Latency: {latency:.2f}s")
            
            return {
                "content": response.content,
                "provider": provider,
                "model": model,
                "tokens_used": tokens_used,
                "cost": cost,
                "latency": latency,
                "full_response": response
            }
            
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
    
    async def batch_generate(
        self,
        prompts: List[str],
        system_prompt: Optional[str] = None,
        provider: str = "openai",
        model: str = "gpt-3.5-turbo",
        **kwargs
    ) -> List[Dict]:
        """Batch LLM calls for efficiency"""
        tasks = [
            self.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                provider=provider,
                model=model,
                **kwargs
            )
            for prompt in prompts
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if not isinstance(r, Exception)]
    
    async def generate_with_fallback(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        primary_provider: str = "openai",
        primary_model: str = "gpt-4",
        fallback_provider: str = "anthropic",
        fallback_model: str = "claude-3-sonnet",
        **kwargs
    ) -> Dict:
        """Generate with fallback mechanism"""
        try:
            return await self.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                provider=primary_provider,
                model=primary_model,
                **kwargs
            )
        except Exception as e:
            logger.warning(f"Primary LLM failed, trying fallback: {str(e)}")
            return await self.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                provider=fallback_provider,
                model=fallback_model,
                **kwargs
            )
    
    async def analyze_and_route(
        self,
        query: str,
        available_providers: List[str] = None
    ) -> Dict:
        """
        Analyze query and intelligently route to best LLM
        
        LLM Call #1: Query analysis to determine best model
        """
        # First, analyze the query
        analysis_prompt = f"""
        Analyze this beauty/skincare query and determine:
        1. Complexity level (1-10)
        2. Required reasoning depth (basic, medium, advanced)
        3. Context length needed
        4. Special requirements (creativity, precision, etc.)
        
        Query: {query}
        
        Respond in JSON format:
        {{
            "complexity": int,
            "reasoning_depth": str,
            "context_needed": str,
            "recommended_model_type": str
        }}
        """
        
        # LLM CALL for query analysis
        analysis_result = await self.generate(
            prompt=analysis_prompt,
            system_prompt="You are a query analyzer for beauty AI assistant.",
            provider="openai",
            model="gpt-3.5-turbo"
        )
        
        try:
            analysis = json.loads(analysis_result["content"])
            
            # Route based on analysis
            if analysis["complexity"] >= 8:
                model = "gpt-4" if "openai" in self.clients else "claude-3-opus"
            elif analysis["complexity"] >= 5:
                model = "gpt-4-turbo" if "openai" in self.clients else "claude-3-sonnet"
            else:
                model = "gpt-3.5-turbo" if "openai" in self.clients else "claude-3-haiku"
            
            return {
                "analysis": analysis,
                "recommended_model": model,
                "analysis_cost": analysis_result["cost"]
            }
            
        except json.JSONDecodeError:
            # Default routing if analysis fails
            return {
                "analysis": {"complexity": 5},
                "recommended_model": "gpt-3.5-turbo",
                "analysis_cost": analysis_result["cost"]
            }
    
    def _get_client(self, provider: str, model: str):
        """Get LLM client instance"""
        if provider in self.clients and model in self.clients[provider]:
            return self.clients[provider][model]
        return None
    
    def _calculate_cost(self, provider: str, model: str, callback) -> float:
        """Calculate cost based on provider pricing"""
        if provider == "openai":
            models = settings.LLM_MODELS.get("openai", {})
            if model in models:
                pricing = models[model]
                input_cost = (callback.prompt_tokens / 1000) * pricing["cost_per_1k_input"]
                output_cost = (callback.completion_tokens / 1000) * pricing["cost_per_1k_output"]
                return input_cost + output_cost
        
        elif provider == "anthropic":
            models = settings.LLM_MODELS.get("anthropic", {})
            if model in models:
                pricing = models[model]
                input_cost = (callback.prompt_tokens / 1000) * pricing["cost_per_1k_input"]
                output_cost = (callback.completion_tokens / 1000) * pricing["cost_per_1k_output"]
                return input_cost + output_cost
        
        return 0.0
    
    def get_stats(self) -> Dict:
        """Get LLM usage statistics"""
        return {
            "total_calls": len(self.call_history),
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "average_latency": sum(c.latency for c in self.call_history) / len(self.call_history) if self.call_history else 0,
            "calls_by_provider": self._group_calls_by_provider(),
            "calls_by_model": self._group_calls_by_model()
        }
    
    def _group_calls_by_provider(self) -> Dict:
        """Group calls by provider"""
        groups = {}
        for call in self.call_history:
            groups[call.provider] = groups.get(call.provider, 0) + 1
        return groups
    
    def _group_calls_by_model(self) -> Dict:
        """Group calls by model"""
        groups = {}
        for call in self.call_history:
            key = f"{call.provider}/{call.model}"
            groups[key] = groups.get(key, 0) + 1
        return groups

# Singleton instance
llm_manager = LLMManager()
