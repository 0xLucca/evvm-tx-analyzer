# Transaction Analyzer Tests

This directory contains tests for the transaction analyzer.

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=tx_analyzer --cov-report=html

# Run a specific test
pytest tests/test_transaction_analyzer.py::test_transaction_analyzer_full_flow -v -s
```

## Test Structure

### `test_transaction_analyzer.py`

Main test suite that includes:

1. **`test_transaction_analyzer_full_flow`**: 
   - Tests the complete flow (RPC → Tenderly → OpenRouter)
   - Compares results against a canonical interpretation
   - Validates similarity metrics

2. **`test_transaction_data_structure`**:
   - Validates transaction data structure
   - Ensures all required fields are present

3. **`test_simulation_result_structure`**:
   - Validates Tenderly simulation result structure

## Canonical Comparison

The `test_transaction_analyzer_full_flow` test makes a second LLM call to get a "canonical" reference interpretation. This allows us to:

- Compare the analyzer's output against a reference
- Calculate similarity scores
- Ensure key information is captured correctly

The canonical interpretation uses:
- Lower temperature (0.1) for more consistent results
- More detailed prompt structure
- Explicit instructions for comprehensive analysis

## Test Transaction

The tests use a known transaction:
- **Hash**: `0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819`
- **Type**: USDT token transfer
- **Chain**: Ethereum Mainnet (1)

This transaction is used because:
- It's a simple, well-understood transaction type
- It has clear, verifiable outcomes
- It's a real transaction on mainnet

## Requirements

Tests require:
- Valid `.env` file with API keys
- Active internet connection
- Tenderly and OpenRouter API access

