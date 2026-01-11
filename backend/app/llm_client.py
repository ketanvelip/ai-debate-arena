from abc import ABC, abstractmethod
from typing import List, Dict
from app.config import settings
import openai
import anthropic


class LLMClient(ABC):
    @abstractmethod
    async def generate_response(self, messages: List[Dict[str, str]], max_tokens: int = None) -> str:
        pass


class OpenAIClient(LLMClient):
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model
        self.temperature = settings.llm_temperature
    
    async def generate_response(self, messages: List[Dict[str, str]], max_tokens: int = None) -> str:
        try:
            # Convert messages to Responses API format
            # The Responses API accepts input as an array of message objects
            input_messages = []
            
            for msg in messages:
                # Map 'system' role to 'developer' for Responses API
                role = "developer" if msg["role"] == "system" else msg["role"]
                input_messages.append({
                    "role": role,
                    "content": msg["content"]
                })
            
            # Use Responses API with array input for context
            response = await self.client.responses.create(
                model=self.model,
                input=input_messages,
                temperature=self.temperature,
                max_output_tokens=max_tokens or settings.max_tokens
            )
            
            # Extract text from response
            # The Responses API returns output as a list of content items
            if response.output and len(response.output) > 0:
                output_item = response.output[0]
                
                # Handle different possible output structures
                if isinstance(output_item, str):
                    return output_item.strip()
                elif isinstance(output_item, dict):
                    if 'content' in output_item:
                        content = output_item['content']
                        if isinstance(content, list) and len(content) > 0:
                            return content[0].get('text', '').strip()
                        return str(content).strip()
                    elif 'text' in output_item:
                        return output_item['text'].strip()
                elif hasattr(output_item, 'content'):
                    content = output_item.content
                    if isinstance(content, list) and len(content) > 0:
                        # Handle list of content blocks
                        first_block = content[0]
                        if hasattr(first_block, 'text'):
                            return first_block.text.strip()
                        elif isinstance(first_block, dict) and 'text' in first_block:
                            return first_block['text'].strip()
                    return str(content).strip()
                elif hasattr(output_item, 'text'):
                    return output_item.text.strip()
            
            raise Exception(f"No valid output from OpenAI Responses API. Response structure: {type(response.output)}")
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")


class AnthropicClient(LLMClient):
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-3-opus-20240229"
        self.temperature = settings.llm_temperature
    
    async def generate_response(self, messages: List[Dict[str, str]], max_tokens: int = None) -> str:
        try:
            system_message = next((m["content"] for m in messages if m["role"] == "system"), None)
            user_messages = [m for m in messages if m["role"] != "system"]
            
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens or settings.max_tokens,
                temperature=self.temperature,
                system=system_message,
                messages=user_messages
            )
            return response.content[0].text.strip()
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")


def get_llm_client() -> LLMClient:
    if settings.llm_provider.lower() == "openai":
        return OpenAIClient()
    elif settings.llm_provider.lower() == "anthropic":
        return AnthropicClient()
    else:
        raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
