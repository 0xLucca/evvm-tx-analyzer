# Contract Overrides Example

This file demonstrates how to use contract overrides in the Transaction Analyzer.

## Example JSON File

Save this as `overrides.json`:

```json
{
  "0x93DFFaEd15239Ec77aaaBc79DF3b9818dD3E406A": {
    "storage": {
      "0x0": "0x0000000000000000000000000000000000000000000000000000000000000001",
      "0x1": "0x0000000000000000000000000000000000000000000000000000000000000002"
    },
    "balance": "0x1000000000000000000",
    "code": "0x6080604052348015600f57600080fd5b506004361060325760003560e01c8063..."
  }
}
```

## Field Descriptions

### `storage` (optional)
Maps storage slot addresses (hex strings) to their override values (hex strings).
- **Format**: `"0xSlot": "0xValue"`
- **Example**: `"0x0": "0x0000000000000000000000000000000000000000000000000000000000000001"`
- **Use case**: Override specific storage slots in the contract (e.g., owner addresses, balances, flags)

### `balance` (optional)
Override the contract's ETH balance.
- **Format**: Hex string (e.g., `"0x1000000000000000000"` = 1 ETH)
- **Use case**: Test scenarios with different contract balances

### `code` (optional)
Override the contract's bytecode.
- **Format**: Hex string starting with `0x`
- **Use case**: Test with a different contract implementation

## Usage Examples

### Command Line
```bash
python -m tx_analyzer.main \
  --chain-id 1 \
  --tx-hash 0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819 \
  --contract-overrides overrides.json
```

### Python API
```python
from tx_analyzer import analyze_transaction

overrides = {
    "0x93DFFaEd15239Ec77aaaBc79DF3b9818dD3E406A": {
        "storage": {
            "0x0": "0x0000000000000000000000000000000000000000000000000000000000000001"
        },
        "balance": "0x1000000000000000000"
    }
}

result = analyze_transaction(
    chain_id=1,
    tx_hash="0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
    contract_overrides=overrides
)
```

### REST API (POST)
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "chain_id": 1,
    "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
    "contract_overrides": {
      "0x93DFFaEd15239Ec77aaaBc79DF3b9818dD3E406A": {
        "storage": {
          "0x0": "0x0000000000000000000000000000000000000000000000000000000000000001"
        },
        "balance": "0x1000000000000000000"
      }
    }
  }'
```

## Notes

- All addresses must be valid Ethereum addresses (checksummed format is recommended)
- Storage slots and values must be 32-byte hex strings (66 characters including `0x`)
- Balance values can be hex strings or integers (will be converted to hex)
- Code must be valid bytecode hex string
- You can override multiple contracts by adding more entries to the JSON object

