"""
OpenRouter client for AI-powered transaction interpretation.
"""

from typing import Dict, Any
import requests

from tx_analyzer.config import get_openrouter_config


class OpenRouterClient:
    """Client for interacting with OpenRouter API for AI interpretation."""
    
    def __init__(self):
        """Initialize OpenRouter client with configuration from environment."""
        config = get_openrouter_config()
        self.api_key = config["api_key"]
        
        if not self.api_key:
            raise ValueError(
                "OpenRouter API key not found. Please set OPENROUTER_API_KEY in your .env file"
            )
        
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
    
    def interpret_transaction(
        self,
        tx_data: Dict[str, Any],
        simulation_result: Dict[str, Any],
    ) -> str:
        """
        Use AI to interpret a transaction in plain English.
        
        Args:
            tx_data: Transaction data from RPC
            simulation_result: Simulation results from Tenderly
            
        Returns:
            Plain English interpretation of the transaction
        """
        # Build prompt with transaction and simulation details
        prompt = self._build_prompt(tx_data, simulation_result)
        
        payload = {
            "model": "openai/gpt-4o-mini",  # Using a cost-effective model
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an expert Ethereum transaction analyzer. "
                        "Your task is to explain what a transaction did in clear, "
                        "concise English. Focus on the main actions, token transfers, "
                        "contract interactions, and any state changes."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.3,  # Lower temperature for more consistent explanations
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=self.headers,
                timeout=60,
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except requests.exceptions.RequestException as e:
            raise requests.RequestException(
                f"Failed to interpret transaction: {str(e)}"
            ) from e
    
    def _build_prompt(
        self,
        tx_data: Dict[str, Any],
        simulation_result: Dict[str, Any],
    ) -> str:
        """
        Build a detailed prompt for the AI model.
        
        Args:
            tx_data: Transaction data
            simulation_result: Simulation results
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""Analyze this Ethereum transaction and explain what it did in plain English.

Transaction Details:
- Hash: {tx_data.get('hash', 'N/A')}
- From: {tx_data.get('from', 'N/A')}
- To: {tx_data.get('to', 'N/A')}
- Value: {tx_data.get('value', '0')} wei
- Gas Used: {tx_data.get('receipt', {}).get('gasUsed', 'N/A')}
- Status: {'Success' if tx_data.get('receipt', {}).get('status') == 1 else 'Failed'}
- Input Data: {tx_data.get('input', '0x')[:100]}...

Simulation Results:
{self._format_simulation_result(simulation_result)}

Please provide a clear, concise explanation of:
1. What this transaction did
2. Any token transfers or value movements
3. Any contract interactions
4. The overall purpose and outcome
"""
        return prompt
    
    def _format_simulation_result(self, simulation_result: Dict[str, Any]) -> str:
        """
        Format simulation result for the prompt.
        
        Args:
            simulation_result: Simulation results from Tenderly
            
        Returns:
            Formatted string
        """
        # Tenderly simulation results structure
        # Common fields: transaction, simulation, trace, logs
        
        lines = []
        
        # Check for transaction info
        if "transaction" in simulation_result:
            tx_info = simulation_result["transaction"]
            lines.append(f"- Gas Used: {tx_info.get('gas_used', 'N/A')}")
            lines.append(f"- Status: {tx_info.get('status', 'N/A')}")
            if "logs" in tx_info:
                lines.append(f"- Logs: {len(tx_info.get('logs', []))} events emitted")
        
        # Check for simulation info
        if "simulation" in simulation_result:
            sim_info = simulation_result["simulation"]
            if "gas_used" in sim_info:
                lines.append(f"- Simulated Gas Used: {sim_info.get('gas_used', 'N/A')}")
            if "status" in sim_info:
                lines.append(f"- Simulated Status: {sim_info.get('status', 'N/A')}")
        
        # Check for trace (call trace)
        if "trace" in simulation_result:
            trace = simulation_result["trace"]
            if isinstance(trace, list) and len(trace) > 0:
                lines.append(f"- Call Depth: {len(trace)} levels")
        
        # Check for logs directly
        if "logs" in simulation_result:
            logs = simulation_result["logs"]
            if isinstance(logs, list):
                lines.append(f"- Events: {len(logs)} emitted")
        
        if not lines:
            # Fallback: show key information from the result
            result_str = str(simulation_result)
            if len(result_str) > 500:
                result_str = result_str[:500] + "..."
            lines.append(f"- Raw Result: {result_str}")
        
        return "\n".join(lines) if lines else "No simulation details available"

