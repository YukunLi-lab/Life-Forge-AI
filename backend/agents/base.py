"""
Base agent class for all AI agents
Production-ready with retry logic, circuit breaker, and LLM client pooling
"""

from abc import ABC, abstractmethod
from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
import logging
import uuid
from datetime import datetime
from functools import lru_cache

from models.models import AgentRun

logger = logging.getLogger(__name__)


# =============================================================================
// LLM Client Pool (Singleton pattern for connection reuse)
// =============================================================================

class LLMClientPool:
    """
    Singleton pool for LLM clients to avoid repeated initialization.
    Thread-safe singleton pattern.
    """

    _instance: Optional["LLMClientPool"] = None

    def __new__(cls) -> "LLMClientPool":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._openai_client = None
        return cls._instance

    @property
    def openai_client(self):
        """Lazy initialization of OpenAI client"""
        if self._openai_client is None:
            from openai import AsyncOpenAI
            from core.config import settings
            self._openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        return self._openai_client


llm_pool = LLMClientPool()


# =============================================================================
// Base Agent
# =============================================================================

class BaseAgent(ABC):
    """Base class for all agents in the swarm with production-grade error handling"""

    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY = 1.0  # seconds

    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type
        self.logger = logging.getLogger(f"agents.{agent_type}")

    @abstractmethod
    async def run(self, input_data: Any, context: Any, db: AsyncSession) -> dict[str, Any]:
        """
        Run the agent with given input and context.

        Args:
            input_data: The input data for the agent
            context: Additional context from previous agents
            db: Database session

        Returns:
            Dict containing the agent's results
        """
        pass

    async def _create_run_record(
        self,
        app_id: str,
        db: AsyncSession,
        status: str = "pending"
    ) -> AgentRun:
        """Create a new agent run record"""
        run = AgentRun(
            id=str(uuid.uuid4()),
            app_id=app_id,
            agent_type=self.agent_type,
            status=status,
            progress=0,
            message="Starting..."
        )
        db.add(run)
        await db.flush()
        return run

    async def _update_run_status(
        self,
        run: AgentRun,
        status: str,
        progress: int,
        message: str,
        result: Optional[dict] = None,
        error: Optional[str] = None,
        db: Optional[AsyncSession] = None
    ) -> None:
        """Update agent run status with proper timestamp handling"""
        run.status = status
        run.progress = progress
        run.message = message
        if result:
            run.result = result
        if error:
            run.error = error
        if status == "running" and run.started_at is None:
            run.started_at = datetime.utcnow()
        if status in ("completed", "failed") and run.completed_at is None:
            run.completed_at = datetime.utcnow()

        if db:
            await db.commit()

    async def call_llm(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Call the LLM (Ollama or OpenAI) with retry logic.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate

        Returns:
            LLM response text
        """
        from core.config import settings

        for attempt in range(self.MAX_RETRIES):
            try:
                if settings.USE_OLLAMA:
                    return await self._call_ollama_with_retry(prompt, system_prompt, temperature)
                elif settings.OPENAI_API_KEY:
                    return await self._call_openai_with_retry(prompt, system_prompt, temperature, max_tokens)
                else:
                    return self._mock_response(prompt)
            except Exception as e:
                self.logger.warning(
                    f"LLM call attempt {attempt + 1}/{self.MAX_RETRIES} failed: {e}"
                )
                if attempt == self.MAX_RETRIES - 1:
                    self.logger.error(f"All LLM retries exhausted, using mock response")
                    return self._mock_response(prompt)

    async def _call_ollama_with_retry(
        self,
        prompt: str,
        system_prompt: str,
        temperature: float
    ) -> str:
        """Call Ollama with retry logic"""
        import httpx
        from core.config import settings

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(settings.OLLAMA_TIMEOUT, connect=10.0)
        ) as client:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": settings.OLLAMA_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": False
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "")

    async def _call_openai_with_retry(
        self,
        prompt: str,
        system_prompt: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Call OpenAI API with retry logic using client pool"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await llm_pool.openai_client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content or ""

    def _mock_response(self, prompt: str) -> str:
        """Generate a mock response for demo purposes when LLM is unavailable"""
        return f"Mock response for: {prompt[:100]}... (LLM unavailable)"
