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
            "model": "google/gemini-2.5-flash",  # Using a cost-effective model
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an expert Ethereum transaction analyzer with deep knowledge of "
                        "EVM transactions, smart contracts, and the EVVM (EVM-in-EVM) project. "
                        "EVVM is a project that emulates an EVM inside an EVM, allowing for "
                        "nested execution environments. You can explain any transaction, including "
                        "complex EVVM transactions that involve nested contract calls and state changes. "
                        "Your task is to explain what a transaction did in clear, concise English. "
                        "IMPORTANT: Your response must be a SHORT PARAGRAPH (2-4 sentences maximum). "
                        "Do not use bullet points, numbered lists, or multiple paragraphs. "
                        "Write a single, flowing paragraph that covers the main actions, token transfers, "
                        "contract interactions, state changes, and any EVVM-specific behaviors. "
                        "When analyzing transactions, pay special attention to function selectors and "
                        "match them to known function signatures to provide accurate interpretations."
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
        # Extract function selector from input data
        input_data = tx_data.get('input', '0x')
        # Normalize input data - ensure it starts with 0x and is lowercase
        if input_data and not input_data.startswith('0x'):
            input_data = '0x' + input_data
        input_data = input_data.lower()
        
        # Extract 4-byte selector (0x + 8 hex chars = 10 chars total)
        function_selector = input_data[:10] if len(input_data) >= 10 else 'N/A'
        
        # Get name service function info
        name_service_info = self._get_name_service_function_info(function_selector)
        
        prompt = f"""Analyze this Ethereum transaction and explain what it did in plain English.

Transaction Details:
- Hash: {tx_data.get('hash', 'N/A')}
- From: {tx_data.get('from', 'N/A')}
- To: {tx_data.get('to', 'N/A')}
- Value: {tx_data.get('value', '0')} wei
- Gas Used: {tx_data.get('receipt', {}).get('gasUsed', 'N/A')}
- Status: {'Success' if tx_data.get('receipt', {}).get('status') == 1 else 'Failed'}
- Function Selector: {function_selector}
- Input Data: {input_data}

{name_service_info}

Simulation Results:
{self._format_simulation_result(simulation_result)}

Provide a SHORT PARAGRAPH (2-4 sentences) explaining what this transaction did. 

CRITICAL: If a function name was detected above (e.g., "registrationUsername", "makeOffer", etc.), you MUST use that exact function name in your explanation. Start your paragraph by stating "This transaction calls the [function name] function..." or similar.

Include:
- The function called (use the exact function name if detected above)
- Any token transfers or value movements
- Contract interactions and nested calls (especially for EVVM transactions)
- State changes and their implications
- The overall purpose and outcome
- Any EVM-in-EVM specific behaviors if this is an EVVM transaction

Write as a single, flowing paragraph without bullet points or numbered lists. Be specific about function names - if a function was detected above, you must reference it by name in your explanation.
"""
        return prompt
    
    def _get_name_service_function_info(self, function_selector: str) -> str:
        """
        Get name service function information based on selector.
        
        Args:
            function_selector: The 4-byte function selector (e.g., "0x5d232a55")
            
        Returns:
            Formatted string with function information if found
        """
        # Name Service function selectors
        name_service_functions = {
            "0x5d232a55": "preRegistrationUsername(address,bytes32,uint256,bytes,uint256,uint256,bool,bytes)",
            "0xafabc8db": "registrationUsername(address,string,uint256,uint256,bytes,uint256,uint256,bool,bytes)",
            "0xd82e5d8b": "makeOffer(address,string,uint256,uint256,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x5761d8ed": "withdrawOffer(address,string,uint256,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x8e3bde43": "acceptOffer(address,string,uint256,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x35723e23": "renewUsername(address,string,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x4cfe021f": "addCustomMetadata(address,string,string,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x8adf3927": "removeCustomMetadata(address,string,uint256,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x3ca44e54": "flushCustomMetadata(address,string,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x044695cb": "flushUsername(address,string,uint256,bytes,uint256,uint256,bool,bytes)",
            "0x147bf6c4": "proposeAdmin(address)",
            "0x88ecb91f": "cancelProposeAdmin()",
            "0xeba5e53e": "acceptProposeAdmin()",
            "0x007802df": "proposeWithdrawPrincipalTokens(uint256)",
            "0xcf1dc146": "cancelWithdrawPrincipalTokens()",
            "0xe7849f62": "claimWithdrawPrincipalTokens()",
            "0xa6ba51ca": "proposeChangeEvvmAddress(address)",
            "0x24866f15": "cancelChangeEvvmAddress()",
            "0x48ffba55": "acceptChangeEvvmAddress()",
            "0xbcd5a47c": "hashUsername(string,uint256)",
            "0x7126b2a3": "verifyIfIdentityExists(string)",
            "0x86c8ac58": "strictVerifyIfIdentityExist(string)",
            "0x0d3dcb9f": "getOwnerOfIdentity(string)",
            "0x0c78d2c6": "verifyStrictAndGetOwnerOfIdentity(string)",
            "0x75dab53b": "seePriceToRenew(string)",
            "0x36e7a1b8": "getPriceToAddCustomMetadata()",
            "0x99e7bac2": "getPriceToRemoveCustomMetadata()",
            "0x1f4131fb": "getPriceToFlushCustomMetadata(string)",
            "0x54dc585d": "getPriceToFlushUsername(string)",
            "0xa9e6f37f": "checkIfNameServiceNonceIsAvailable(address,uint256)",
            "0xf69c6dec": "isUsernameAvailable(string)",
            "0xc97da33e": "getIdentityBasicMetadata(string)",
            "0x6b5bb1ca": "getAmountOfCustomMetadata(string)",
            "0xb19517dd": "getFullCustomMetadataOfIdentity(string)",
            "0xf6d0ecbe": "getSingleCustomMetadataOfIdentity(string,uint256)",
            "0x7bd9da7a": "getCustomMetadataMaxSlotsOfIdentity(string)",
            "0xd7fd3134": "getOffersOfUsername(string)",
            "0x43a82d67": "getSingleOfferOfUsername(string,uint256)",
            "0xfe7ab683": "getLengthOfOffersUsername(string)",
            "0x22afca38": "getExpireDateOfIdentity(string)",
            "0xbc91a428": "getPriceOfRegistration(string)",
            "0x6e9960c3": "getAdmin()",
            "0x5548a762": "getAdminFullDetails()",
            "0xd2234a1a": "getProposedWithdrawAmountFullDetails()",
            "0x0d1ffe3a": "getEvvmAddress()",
            "0x49166379": "getEvvmAddressFullDetails()",
        }
        
        # Function name mapping for better readability
        function_names = {
            "0x5d232a55": "preRegistrationUsername",
            "0xafabc8db": "registrationUsername",
            "0xd82e5d8b": "makeOffer",
            "0x5761d8ed": "withdrawOffer",
            "0x8e3bde43": "acceptOffer",
            "0x35723e23": "renewUsername",
            "0x4cfe021f": "addCustomMetadata",
            "0x8adf3927": "removeCustomMetadata",
            "0x3ca44e54": "flushCustomMetadata",
            "0x044695cb": "flushUsername",
            "0x147bf6c4": "proposeAdmin",
            "0x88ecb91f": "cancelProposeAdmin",
            "0xeba5e53e": "acceptProposeAdmin",
            "0x007802df": "proposeWithdrawPrincipalTokens",
            "0xcf1dc146": "cancelWithdrawPrincipalTokens",
            "0xe7849f62": "claimWithdrawPrincipalTokens",
            "0xa6ba51ca": "proposeChangeEvvmAddress",
            "0x24866f15": "cancelChangeEvvmAddress",
            "0x48ffba55": "acceptChangeEvvmAddress",
            "0xbcd5a47c": "hashUsername",
            "0x7126b2a3": "verifyIfIdentityExists",
            "0x86c8ac58": "strictVerifyIfIdentityExist",
            "0x0d3dcb9f": "getOwnerOfIdentity",
            "0x0c78d2c6": "verifyStrictAndGetOwnerOfIdentity",
            "0x75dab53b": "seePriceToRenew",
            "0x36e7a1b8": "getPriceToAddCustomMetadata",
            "0x99e7bac2": "getPriceToRemoveCustomMetadata",
            "0x1f4131fb": "getPriceToFlushCustomMetadata",
            "0x54dc585d": "getPriceToFlushUsername",
            "0xa9e6f37f": "checkIfNameServiceNonceIsAvailable",
            "0xf69c6dec": "isUsernameAvailable",
            "0xc97da33e": "getIdentityBasicMetadata",
            "0x6b5bb1ca": "getAmountOfCustomMetadata",
            "0xb19517dd": "getFullCustomMetadataOfIdentity",
            "0xf6d0ecbe": "getSingleCustomMetadataOfIdentity",
            "0x7bd9da7a": "getCustomMetadataMaxSlotsOfIdentity",
            "0xd7fd3134": "getOffersOfUsername",
            "0x43a82d67": "getSingleOfferOfUsername",
            "0xfe7ab683": "getLengthOfOffersUsername",
            "0x22afca38": "getExpireDateOfIdentity",
            "0xbc91a428": "getPriceOfRegistration",
            "0x6e9960c3": "getAdmin",
            "0x5548a762": "getAdminFullDetails",
            "0xd2234a1a": "getProposedWithdrawAmountFullDetails",
            "0x0d1ffe3a": "getEvvmAddress",
            "0x49166379": "getEvvmAddressFullDetails",
        }
        
        # Normalize selector to lowercase for matching
        if function_selector == 'N/A' or not function_selector:
            return ""
        
        # Ensure selector is properly formatted (0x + 8 hex chars)
        normalized_selector = function_selector.lower()
        if not normalized_selector.startswith('0x'):
            normalized_selector = '0x' + normalized_selector
        # Pad to 10 characters if needed (0x + 8 hex digits)
        if len(normalized_selector) < 10:
            normalized_selector = normalized_selector.ljust(10, '0')
        # Take only first 10 characters (0x + 8 hex digits)
        normalized_selector = normalized_selector[:10]
        
        if normalized_selector in name_service_functions:
            func_name = function_names.get(normalized_selector, "Unknown")
            func_sig = name_service_functions[normalized_selector]
            return f"""
IMPORTANT: Name Service Function Detected!
- Function Name: {func_name}
- Function Signature: {func_sig}
- Selector: {normalized_selector}

You MUST use the function name "{func_name}" in your explanation. This is a Name Service contract interaction. 
Explain what the {func_name} function does based on its signature: {func_sig}
Describe the parameters it expects and what this transaction accomplishes.
"""
        
        return ""
    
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

