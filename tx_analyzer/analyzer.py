"""
Main transaction analyzer orchestration logic.
"""

from typing import Dict, Any, Optional
import requests
from tx_analyzer.rpc_client import RPCClient
from tx_analyzer.tenderly_client import TenderlyClient
from tx_analyzer.openrouter_client import OpenRouterClient


def analyze_transaction(
    chain_id: int,
    tx_hash: str,
    block_number: Optional[int] = None,
    contract_overrides: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Analyze a transaction and return a human-readable interpretation.
    
    This function:
    1. Fetches transaction details from the RPC node
    2. Emulates the transaction using Tenderly
    3. Uses OpenRouter AI to generate a plain English explanation
    
    Args:
        chain_id: The chain ID where the transaction exists
        tx_hash: The transaction hash to analyze
        block_number: Optional block number to simulate at (defaults to transaction's block)
        contract_overrides: Optional dictionary mapping contract addresses to override parameters.
            Format: {
                "0xContractAddress": {
                    "storage": {"0xSlot": "0xValue", ...},
                    "code": "0xBytecode",
                    "balance": "0xBalance"
                }
            }
        
    Returns:
        Dictionary containing:
            - transaction: Original transaction data
            - simulation: Tenderly simulation results
            - interpretation: Plain English explanation
            
    Raises:
        ValueError: If chain_id or tx_hash is invalid, or if API keys are missing
        ConnectionError: If RPC connection fails
        requests.RequestException: If Tenderly or OpenRouter API calls fail
        Exception: For other errors during analysis
        
    Example:
        >>> result = analyze_transaction(chain_id=1, tx_hash="0x1234...")
        >>> print(result["interpretation"])
        "This transaction transferred 1 ETH from 0xABC... to 0xDEF..."
        
    Example with contract overrides:
        >>> overrides = {
        ...     "0x6b175474e89094c44da98b954eedeac495271d0f": {
        ...         "storage": {"0x0": "0x1"}  # Override storage slot 0
        ...     }
        ... }
        >>> result = analyze_transaction(
        ...     chain_id=1,
        ...     tx_hash="0x1234...",
        ...     contract_overrides=overrides
        ... )
    """
    if not chain_id or chain_id <= 0:
        raise ValueError(f"Invalid chain_id: {chain_id}")
    
    if not tx_hash or not isinstance(tx_hash, str) or not tx_hash.startswith("0x"):
        raise ValueError(f"Invalid transaction hash: {tx_hash}")
    
    # Step 1: Fetch transaction details from RPC
    rpc_client = RPCClient(chain_id)
    tx_data = rpc_client.get_transaction(tx_hash)
    
    # Use transaction's block number if not specified
    if block_number is None:
        block_number = tx_data["blockNumber"]
    
    # Step 2: Emulate transaction using Tenderly (required)
    # Try simulating by hash first (simpler and more reliable)
    tenderly_client = TenderlyClient()
    try:
        simulation_result = tenderly_client.simulate_transaction(
            chain_id=chain_id,
            tx_hash=tx_hash,
            block_number=block_number,
            contract_overrides=contract_overrides,
        )
    except requests.RequestException:
        # Fallback to manual transaction construction if hash simulation fails
        simulation_result = tenderly_client.simulate_transaction_at_block(
            chain_id=chain_id,
            tx_data=tx_data,
            block_number=block_number,
            contract_overrides=contract_overrides,
        )
    
    # Step 3: Generate AI interpretation (required)
    openrouter_client = OpenRouterClient()
    interpretation = openrouter_client.interpret_transaction(
        tx_data=tx_data,
        simulation_result=simulation_result,
    )
    
    return {
        "transaction": tx_data,
        "simulation": simulation_result,
        "interpretation": interpretation,
        "chain_id": chain_id,
        "tx_hash": tx_hash,
        "block_number": block_number,
    }

