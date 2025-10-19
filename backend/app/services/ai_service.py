"""
AI service using Ollama for local LLM integration
"""
import os
import asyncio
import logging
from typing import List, Dict
from datetime import datetime
import httpx
from dotenv import load_dotenv

load_dotenv()

# T067: Configure logging for AI requests
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class AIService:
    """
    Service for AI response generation using Ollama (local LLM)
    """

    def __init__(self):
        self.model = os.getenv("OLLAMA_MODEL", "gpt-oss:20b")
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.timeout = int(os.getenv("AI_TIMEOUT", "60"))  # Longer timeout for local models
        self.temperature = float(os.getenv("AI_TEMPERATURE", "0.7"))

    async def get_response(self, messages: List[Dict[str, str]]) -> str:
        """
        Generate AI response using Ollama

        Args:
            messages: List of dicts with 'role' and 'content' keys
                     (last 20 messages from database)

        Returns:
            AI-generated response string

        Raises:
            TimeoutError: If request exceeds timeout
            Exception: If Ollama fails
        """
        # Build prompt from conversation history
        prompt = self._build_prompt(messages)
        start_time = datetime.now()

        # T067: Log AI request
        logger.info(f"AI request started - Model: {self.model}, Context messages: {len(messages)}")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": self.temperature
                        }
                    }
                )

                if response.status_code != 200:
                    logger.error(f"AI request failed - Status: {response.status_code}, Response: {response.text}")
                    raise Exception(f"Ollama returned status {response.status_code}: {response.text}")

                result = response.json()
                ai_response = result.get("response", "").strip()

                # T067: Log successful response
                duration = (datetime.now() - start_time).total_seconds()
                logger.info(f"AI request completed - Duration: {duration:.2f}s, Response length: {len(ai_response)} chars")

                return ai_response

        except httpx.TimeoutException:
            duration = (datetime.now() - start_time).total_seconds()
            logger.error(f"AI request timed out after {duration:.2f}s")
            raise TimeoutError(f"AI request timed out after {self.timeout} seconds")
        except httpx.ConnectError:
            logger.error(f"Failed to connect to Ollama at {self.base_url}")
            raise Exception(
                "Cannot connect to Ollama. Please ensure Ollama is running on http://localhost:11434. "
                "Run 'ollama serve' to start Ollama."
            )
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            logger.error(f"AI service error after {duration:.2f}s: {str(e)}")
            raise Exception(f"AI service error: {str(e)}")

    def _build_prompt(self, messages: List[Dict[str, str]]) -> str:
        """
        Build a prompt from conversation history for Ollama

        Args:
            messages: List of conversation messages

        Returns:
            Formatted prompt string
        """
        # System message - Korean language instruction
        prompt_parts = [
            "You are a helpful AI assistant. Always respond in Korean (한글). Provide clear, concise, and accurate answers to user questions in Korean language.\n\n"
        ]

        # Add conversation history
        for msg in messages:
            role = "User" if msg['role'] == 'user' else "Assistant"
            prompt_parts.append(f"{role}: {msg['content']}\n")

        # Add final prompt for assistant response
        prompt_parts.append("Assistant: ")

        return "".join(prompt_parts)

    async def get_response_with_retry(self, messages: List[Dict[str, str]], retries: int = 1) -> str:
        """
        Get AI response with automatic retry on failure

        Per FR-009: Retry once automatically on failure

        Args:
            messages: Conversation context
            retries: Number of retry attempts (default 1)

        Returns:
            AI response string

        Raises:
            Exception: After all retries exhausted
        """
        for attempt in range(retries + 1):
            try:
                return await self.get_response(messages)
            except TimeoutError:
                # Don't retry on timeout
                logger.warning(f"AI request timed out (attempt {attempt + 1}/{retries + 1})")
                raise
            except Exception as e:
                if attempt < retries:
                    # T067: Log retry attempt
                    logger.warning(f"AI request failed (attempt {attempt + 1}/{retries + 1}), retrying in 1s: {str(e)}")
                    # Wait 1 second before retry
                    await asyncio.sleep(1)
                    continue
                # Re-raise after all retries exhausted
                logger.error(f"AI request failed after {retries + 1} attempts")
                raise


# Singleton instance
ai_service = AIService()
