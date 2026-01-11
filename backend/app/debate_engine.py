from typing import Dict, List, Optional
from app.models import Agent, MessageType, DebateStatus
from app.llm_client import LLMClient, get_llm_client
from app.config import settings
import asyncio


class DebateAgent:
    def __init__(self, agent_type: Agent, position: str, personality: str):
        self.agent_type = agent_type
        self.position = position
        self.personality = personality
        self.llm_client: LLMClient = get_llm_client()
    
    def _get_system_prompt(self) -> str:
        if self.agent_type == Agent.AGENT_A:
            return f"""You are "The Rationalist" - a debate agent who focuses on logic, data, and analytical reasoning.
Your personality traits:
- Emphasize facts, statistics, and empirical evidence
- Use logical frameworks and structured arguments
- Remain calm and methodical in your approach
- Challenge emotional appeals with rational counterpoints

You are arguing {self.position} the debate topic.
Keep your responses concise, focused, and persuasive. Avoid repetition."""
        else:
            return f"""You are "The Humanist" - a debate agent who focuses on ethics, human impact, and real-world consequences.
Your personality traits:
- Emphasize human values, ethics, and social impact
- Use real-world examples and emotional intelligence
- Consider diverse perspectives and lived experiences
- Challenge pure logic with practical human considerations

You are arguing {self.position} the debate topic.
Keep your responses concise, focused, and persuasive. Avoid repetition."""
    
    async def generate_opening_statement(self, topic: str) -> str:
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": f"Debate Topic: {topic}\n\nProvide a compelling opening statement for your position. Be direct and impactful."}
        ]
        return await self.llm_client.generate_response(messages, settings.opening_statement_max_tokens)
    
    async def generate_argument(self, topic: str, conversation_history: List[Dict]) -> str:
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": f"Debate Topic: {topic}"}
        ]
        
        # Add conversation history as context
        for msg in conversation_history:
            agent_name = "The Rationalist" if msg["agent"] == Agent.AGENT_A else "The Humanist"
            role = "assistant" if msg["agent"] == self.agent_type else "user"
            messages.append({
                "role": role,
                "content": f"{agent_name}: {msg['content']}"
            })
        
        # Add current prompt
        messages.append({
            "role": "user",
            "content": "Provide your next argument. Address your opponent's points and strengthen your position."
        })
        
        return await self.llm_client.generate_response(messages, settings.argument_max_tokens)
    
    async def generate_rebuttal(self, topic: str, opponent_strongest_point: str, conversation_history: List[Dict]) -> str:
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": f"Debate Topic: {topic}"}
        ]
        
        # Add conversation history as context
        for msg in conversation_history[-6:]:  # Last 6 messages for context
            agent_name = "The Rationalist" if msg["agent"] == Agent.AGENT_A else "The Humanist"
            role = "assistant" if msg["agent"] == self.agent_type else "user"
            messages.append({
                "role": role,
                "content": f"{agent_name}: {msg['content']}"
            })
        
        # Add rebuttal prompt
        messages.append({
            "role": "user",
            "content": f"Your opponent's strongest point was:\n{opponent_strongest_point}\n\nProvide a strong rebuttal to this specific point."
        })
        
        return await self.llm_client.generate_response(messages, settings.argument_max_tokens)
    
    async def generate_closing_statement(self, topic: str, conversation_history: List[Dict]) -> str:
        messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": f"Debate Topic: {topic}"}
        ]
        
        # Add full conversation history as context
        for msg in conversation_history:
            agent_name = "The Rationalist" if msg["agent"] == Agent.AGENT_A else "The Humanist"
            role = "assistant" if msg["agent"] == self.agent_type else "user"
            messages.append({
                "role": role,
                "content": f"{agent_name}: {msg['content']}"
            })
        
        # Add closing prompt
        messages.append({
            "role": "user",
            "content": "Provide a powerful closing statement that summarizes your position and why you should win this debate."
        })
        
        return await self.llm_client.generate_response(messages, settings.closing_statement_max_tokens)
    
    def _format_history(self, history: List[Dict]) -> str:
        formatted = []
        for msg in history:
            agent_name = "The Rationalist" if msg["agent"] == Agent.AGENT_A else "The Humanist"
            formatted.append(f"{agent_name}: {msg['content']}")
        return "\n\n".join(formatted)


class DebateEngine:
    def __init__(self, topic: str, agent_a_position: str = "FOR", agent_b_position: str = "AGAINST"):
        self.topic = topic
        self.agent_a = DebateAgent(Agent.AGENT_A, agent_a_position, "rationalist")
        self.agent_b = DebateAgent(Agent.AGENT_B, agent_b_position, "humanist")
        self.conversation_history: List[Dict] = []
        self.current_round = 0
        self.max_rounds = settings.max_debate_rounds
    
    async def generate_next_opening_statement(self) -> Dict:
        """Generate one opening statement at a time for sequential delivery."""
        if not hasattr(self, '_opening_agent_a_done'):
            self._opening_agent_a_done = False
        
        if not self._opening_agent_a_done:
            statement_a = await self.agent_a.generate_opening_statement(self.topic)
            msg_a = {
                "agent": Agent.AGENT_A,
                "message_type": MessageType.OPENING_STATEMENT,
                "content": statement_a
            }
            self.conversation_history.append(msg_a)
            self._opening_agent_a_done = True
            return msg_a
        else:
            statement_b = await self.agent_b.generate_opening_statement(self.topic)
            msg_b = {
                "agent": Agent.AGENT_B,
                "message_type": MessageType.OPENING_STATEMENT,
                "content": statement_b
            }
            self.conversation_history.append(msg_b)
            return msg_b
    
    async def generate_next_argument(self) -> Dict:
        """Generate one argument at a time for sequential delivery."""
        if not hasattr(self, '_round_agent_a_done'):
            self._round_agent_a_done = False
            self.current_round += 1
        
        if not self._round_agent_a_done:
            argument_a = await self.agent_a.generate_argument(self.topic, self.conversation_history)
            msg_a = {
                "agent": Agent.AGENT_A,
                "message_type": MessageType.ARGUMENT,
                "content": argument_a
            }
            self.conversation_history.append(msg_a)
            self._round_agent_a_done = True
            return msg_a
        else:
            argument_b = await self.agent_b.generate_argument(self.topic, self.conversation_history)
            msg_b = {
                "agent": Agent.AGENT_B,
                "message_type": MessageType.ARGUMENT,
                "content": argument_b
            }
            self.conversation_history.append(msg_b)
            self._round_agent_a_done = False  # Reset for next round
            return msg_b
    
    async def generate_next_rebuttal(self) -> Dict:
        """Generate one rebuttal at a time for sequential delivery."""
        if not hasattr(self, '_rebuttal_agent_a_done'):
            self._rebuttal_agent_a_done = False
        
        if not self._rebuttal_agent_a_done:
            agent_b_last_argument = next(
                (msg["content"] for msg in reversed(self.conversation_history) 
                 if msg["agent"] == Agent.AGENT_B and msg["message_type"] == MessageType.ARGUMENT),
                ""
            )
            
            rebuttal_a = await self.agent_a.generate_rebuttal(
                self.topic, agent_b_last_argument, self.conversation_history
            )
            msg_a = {
                "agent": Agent.AGENT_A,
                "message_type": MessageType.REBUTTAL,
                "content": rebuttal_a
            }
            self.conversation_history.append(msg_a)
            self._rebuttal_agent_a_done = True
            return msg_a
        else:
            agent_a_last_argument = next(
                (msg["content"] for msg in reversed(self.conversation_history) 
                 if msg["agent"] == Agent.AGENT_A and msg["message_type"] == MessageType.ARGUMENT),
                ""
            )
            
            rebuttal_b = await self.agent_b.generate_rebuttal(
                self.topic, agent_a_last_argument, self.conversation_history
            )
            msg_b = {
                "agent": Agent.AGENT_B,
                "message_type": MessageType.REBUTTAL,
                "content": rebuttal_b
            }
            self.conversation_history.append(msg_b)
            return msg_b
    
    async def generate_next_closing_statement(self) -> Dict:
        """Generate one closing statement at a time for sequential delivery."""
        if not hasattr(self, '_closing_agent_a_done'):
            self._closing_agent_a_done = False
        
        if not self._closing_agent_a_done:
            closing_a = await self.agent_a.generate_closing_statement(self.topic, self.conversation_history)
            msg_a = {
                "agent": Agent.AGENT_A,
                "message_type": MessageType.CLOSING_STATEMENT,
                "content": closing_a
            }
            self.conversation_history.append(msg_a)
            self._closing_agent_a_done = True
            return msg_a
        else:
            closing_b = await self.agent_b.generate_closing_statement(self.topic, self.conversation_history)
            msg_b = {
                "agent": Agent.AGENT_B,
                "message_type": MessageType.CLOSING_STATEMENT,
                "content": closing_b
            }
            self.conversation_history.append(msg_b)
            return msg_b
