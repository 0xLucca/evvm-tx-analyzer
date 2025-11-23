"""
Command-line interface for transaction analyzer.
"""

import argparse
import json
import sys
from typing import Optional, Dict, Any

from tx_analyzer.analyzer import analyze_transaction


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Analyze Ethereum transactions and get plain English explanations"
    )
    parser.add_argument(
        "--chain-id",
        type=int,
        required=True,
        help="Chain ID (e.g., 1 for Ethereum mainnet)",
    )
    parser.add_argument(
        "--tx-hash",
        type=str,
        required=True,
        help="Transaction hash (0x...)",
    )
    parser.add_argument(
        "--block-number",
        type=int,
        default=None,
        help="Optional block number to simulate at (defaults to transaction's block)",
    )
    parser.add_argument(
        "--output",
        type=str,
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--contract-overrides",
        type=str,
        default=None,
        help="Path to JSON file containing contract overrides. Format: {\"0xAddress\": {\"storage\": {\"0xSlot\": \"0xValue\"}, \"code\": \"0xBytecode\", \"balance\": \"0xBalance\"}}",
    )
    
    args = parser.parse_args()
    
    # Parse contract overrides if provided
    contract_overrides: Optional[Dict[str, Dict[str, Any]]] = None
    if args.contract_overrides:
        try:
            with open(args.contract_overrides, "r") as f:
                contract_overrides = json.load(f)
        except FileNotFoundError:
            print(f"Error: Contract overrides file not found: {args.contract_overrides}", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in contract overrides file: {str(e)}", file=sys.stderr)
            sys.exit(1)
    
    try:
        result = analyze_transaction(
            chain_id=args.chain_id,
            tx_hash=args.tx_hash,
            block_number=args.block_number,
            contract_overrides=contract_overrides,
        )
        
        if args.output == "json":
            print(json.dumps(result, indent=2))
        else:
            print("\n" + "=" * 80)
            print("TRANSACTION ANALYSIS")
            print("=" * 80)
            print(f"\nChain ID: {result['chain_id']}")
            print(f"Transaction Hash: {result['tx_hash']}")
            print(f"Block Number: {result['block_number']}")
            print(f"\nFrom: {result['transaction']['from']}")
            print(f"To: {result['transaction'].get('to', 'Contract Creation')}")
            print(f"Value: {result['transaction']['value']} wei")
            print(f"Status: {'Success' if result['transaction']['receipt']['status'] == 1 else 'Failed'}")
            print("\n" + "-" * 80)
            print("INTERPRETATION")
            print("-" * 80)
            print(f"\n{result['interpretation']}\n")
            print("=" * 80)
        
        sys.exit(0)
        
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

