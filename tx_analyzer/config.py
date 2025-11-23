"""
Configuration management for chain ID to RPC endpoint mapping.
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Default RPC endpoints for common chains
DEFAULT_RPC_MAPPING: Dict[int, str] = {
    1: "https://eth.llamarpc.com",  # Ethereum Mainnet
    5: "https://eth-goerli.g.alchemy.com/v2/demo",  # Goerli Testnet
    10: "https://optimism.llamarpc.com",  # Optimism
    56: "https://bsc-dataseed.binance.org",  # BSC
    137: "https://polygon.llamarpc.com",  # Polygon
    42161: "https://arbitrum.llamarpc.com",  # Arbitrum
    43114: "https://avalanche.public-rpc.com",  # Avalanche
    8453: "https://base.llamarpc.com",  # Base
    11155111: "https://0xrpc.io/sep",  # Sepolia Testnet
}


def get_rpc_url(chain_id: int) -> Optional[str]:
    """
    Get RPC URL for a given chain ID.
    
    Priority:
    1. Custom RPC from environment variable
    2. Default RPC mapping
    
    Args:
        chain_id: The chain ID to get RPC for
        
    Returns:
        RPC URL string or None if not found
    """
    # Check for custom RPCs in environment
    custom_rpcs = os.getenv("CUSTOM_RPCS", "")
    if custom_rpcs:
        for rpc_entry in custom_rpcs.split(","):
            parts = rpc_entry.strip().split(":")
            if len(parts) == 2 and int(parts[0]) == chain_id:
                return parts[1]
    
    # Fall back to default mapping
    return DEFAULT_RPC_MAPPING.get(chain_id)


def get_tenderly_config() -> Dict[str, str]:
    """
    Get Tenderly configuration from environment variables.
    
    Returns:
        Dictionary with TENDERLY_ACCESS_KEY, TENDERLY_PROJECT_SLUG, TENDERLY_USERNAME
    """
    return {
        "access_key": os.getenv("TENDERLY_ACCESS_KEY", ""),
        "project_slug": os.getenv("TENDERLY_PROJECT_SLUG", ""),
        "username": os.getenv("TENDERLY_USERNAME", ""),
    }


def get_openrouter_config() -> Dict[str, str]:
    """
    Get OpenRouter configuration from environment variables.
    
    Accepts both OPENROUTER_API_KEY and OPENAI_API_KEY (OpenRouter accepts OpenAI keys).
    Prefers OPENROUTER_API_KEY if both are set.
    
    Returns:
        Dictionary with api_key
    """
    # Prefer OPENROUTER_API_KEY, but also accept OPENAI_API_KEY as fallback
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    return {
        "api_key": api_key,
    }

