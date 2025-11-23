# Architecture Overview

## System Design

The Transaction Analyzer is designed as a modular Python package that orchestrates three main services:

1. **RPC Client** - Fetches transaction data from blockchain nodes
2. **Tenderly Client** - Emulates transaction execution
3. **OpenRouter Client** - Generates AI-powered interpretations

## Data Flow

```
User Input (chain_id, tx_hash)
    ↓
analyze_transaction()
    ↓
RPCClient.get_transaction()
    ↓ (tx_data)
TenderlyClient.simulate_transaction_at_block()
    ↓ (simulation_result)
OpenRouterClient.interpret_transaction()
    ↓
Return: {transaction, simulation, interpretation}
```

## Components

### `config.py`
- Manages chain ID to RPC endpoint mapping
- Loads environment variables
- Provides configuration getters

### `rpc_client.py`
- Wraps Web3.py for RPC interactions
- Fetches transaction and receipt data
- Handles blockchain-specific data conversions

### `tenderly_client.py`
- Interfaces with Tenderly API
- Simulates transactions at specific blocks
- Returns detailed execution traces

### `openrouter_client.py`
- Integrates with OpenRouter AI API
- Builds prompts from transaction and simulation data
- Formats AI responses

### `analyzer.py`
- Main orchestration logic
- Coordinates all components
- Handles errors and validation

### `main.py`
- CLI entry point
- Argument parsing
- Output formatting

## Error Handling

Each component raises specific exceptions:
- `ValueError` for invalid inputs
- `ConnectionError` for RPC failures
- `requests.RequestException` for API failures

The main analyzer function catches and re-raises with context.

## Configuration

Configuration is loaded from:
1. Environment variables (`.env` file)
2. Default RPC mappings (in `config.py`)
3. Custom RPC overrides (via `CUSTOM_RPCS` env var)

## Future Enhancements

- FastAPI REST API wrapper
- Caching layer for repeated analyses
- Batch processing support
- WebSocket for real-time updates

