"""
Test suite for transaction analyzer with canonical comparison.
"""

import pytest
from tx_analyzer.analyzer import analyze_transaction
from tx_analyzer.openrouter_client import OpenRouterClient


# Test transaction: USDT transfer
# Hash: 0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819
# This is a known transaction that we can use for testing
TEST_CHAIN_ID = 1
TEST_TX_HASH = "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"


def get_canonical_interpretation(tx_data: dict, simulation_result: dict) -> str:
    """
    Get a canonical interpretation from OpenRouter for comparison.
    Uses a more detailed prompt to get a reference interpretation.
    """
    client = OpenRouterClient()
    
    # Build a more detailed prompt for canonical interpretation
    prompt = f"""You are an expert Ethereum transaction analyzer. Provide a detailed, canonical analysis of this transaction.

Transaction Details:
- Hash: {tx_data.get('hash', 'N/A')}
- From: {tx_data.get('from', 'N/A')}
- To: {tx_data.get('to', 'N/A')}
- Value: {tx_data.get('value', '0')} wei
- Gas Used: {tx_data.get('receipt', {}).get('gasUsed', 'N/A')}
- Status: {'Success' if tx_data.get('receipt', {}).get('status') == 1 else 'Failed'}
- Input Data: {tx_data.get('input', '0x')}

Simulation Results Available: {'Yes' if simulation_result else 'No'}

Provide a comprehensive, canonical interpretation that includes:
1. Transaction type and purpose
2. Exact token/asset movements with amounts
3. Contract interactions and function calls
4. Overall outcome and significance

Be precise and detailed."""

    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an expert Ethereum transaction analyzer providing canonical, "
                    "detailed interpretations. Be precise with amounts, addresses, and technical details."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0.1,  # Lower temperature for more consistent canonical results
    }
    
    import requests
    from tx_analyzer.config import get_openrouter_config
    
    config = get_openrouter_config()
    api_key = config["api_key"]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        json=payload,
        headers=headers,
        timeout=60,
    )
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"]


def test_transaction_analyzer_full_flow():
    """
    Test the full transaction analyzer flow and compare against canonical interpretation.
    """
    # Run the analyzer
    result = analyze_transaction(
        chain_id=TEST_CHAIN_ID,
        tx_hash=TEST_TX_HASH,
    )
    
    # Verify we got all expected fields
    assert "transaction" in result
    assert "simulation" in result
    assert "interpretation" in result
    assert result["chain_id"] == TEST_CHAIN_ID
    assert result["tx_hash"] == TEST_TX_HASH
    
    # Verify transaction data structure
    tx_data = result["transaction"]
    assert tx_data["hash"] == TEST_TX_HASH.lower().replace("0x", "")
    assert tx_data["from"] is not None
    assert tx_data["to"] is not None
    assert "receipt" in tx_data
    
    # Verify simulation result exists
    assert result["simulation"] is not None
    assert isinstance(result["simulation"], dict)
    
    # Verify interpretation exists and is not empty
    interpretation = result["interpretation"]
    assert interpretation is not None
    assert len(interpretation) > 50  # Should be substantial
    
    # Get canonical interpretation for comparison
    canonical = get_canonical_interpretation(tx_data, result["simulation"])
    
    # Compare key aspects
    # Both should mention USDT or Tether
    assert "usdt" in interpretation.lower() or "tether" in interpretation.lower()
    assert "usdt" in canonical.lower() or "tether" in canonical.lower()
    
    # Both should mention transfer
    assert "transfer" in interpretation.lower()
    assert "transfer" in canonical.lower()
    
    # Both should mention the contract address or token
    usdt_contract = "0xdac17f958d2ee523a2206206994597c13d831ec7"
    assert usdt_contract.lower() in interpretation.lower() or "token" in interpretation.lower()
    
    # Calculate similarity metrics
    interpretation_lower = interpretation.lower()
    canonical_lower = canonical.lower()
    
    # Key terms that should appear in both
    key_terms = ["usdt", "tether", "transfer", "token", "contract", "success"]
    matches = sum(1 for term in key_terms if term in interpretation_lower and term in canonical_lower)
    similarity_score = matches / len(key_terms)
    
    # Print comparison for manual review
    print("\n" + "=" * 80)
    print("INTERPRETATION COMPARISON")
    print("=" * 80)
    print(f"\n📊 Similarity Score: {similarity_score:.1%} ({matches}/{len(key_terms)} key terms match)")
    print("\n📊 ANALYZER RESULT:")
    print("-" * 80)
    print(interpretation)
    print("\n📚 CANONICAL REFERENCE:")
    print("-" * 80)
    print(canonical)
    print("\n" + "=" * 80)
    
    # Assert that interpretations are similar enough
    assert similarity_score >= 0.5, f"Interpretations too different (similarity: {similarity_score:.1%})"
    
    # Both should mention the key aspects
    assert "transfer" in interpretation_lower, "Analyzer result should mention 'transfer'"
    assert "usdt" in interpretation_lower or "tether" in interpretation_lower, "Analyzer result should mention USDT/Tether"


def test_transaction_data_structure():
    """Test that transaction data has the expected structure."""
    result = analyze_transaction(
        chain_id=TEST_CHAIN_ID,
        tx_hash=TEST_TX_HASH,
    )
    
    tx = result["transaction"]
    
    # Required fields
    required_fields = ["hash", "from", "to", "value", "gas", "input", "receipt"]
    for field in required_fields:
        assert field in tx, f"Missing required field: {field}"
    
    # Receipt should have status
    assert "status" in tx["receipt"]
    assert tx["receipt"]["status"] in [0, 1]  # 0 = failed, 1 = success


def test_simulation_result_structure():
    """Test that simulation result has expected structure."""
    result = analyze_transaction(
        chain_id=TEST_CHAIN_ID,
        tx_hash=TEST_TX_HASH,
    )
    
    sim = result["simulation"]
    
    # Should have transaction info
    assert "transaction" in sim or "simulation" in sim or "trace" in sim


if __name__ == "__main__":
    # Run the test
    pytest.main([__file__, "-v", "-s"])

