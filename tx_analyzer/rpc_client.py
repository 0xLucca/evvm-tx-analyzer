"""
RPC client for fetching transaction details from blockchain nodes.
"""

from typing import Dict, Any, Optional, Union
from web3 import Web3
from web3.exceptions import TransactionNotFound, BlockNotFound
from web3.types import TxData, TxReceipt

from tx_analyzer.config import get_rpc_url


class RPCClient:
    """Client for interacting with Ethereum RPC nodes."""
    
    def __init__(self, chain_id: int):
        """
        Initialize RPC client for a specific chain.
        
        Args:
            chain_id: The chain ID to connect to
            
        Raises:
            ValueError: If no RPC URL is found for the chain ID
        """
        self.chain_id = chain_id
        rpc_url = get_rpc_url(chain_id)
        
        if not rpc_url:
            raise ValueError(f"No RPC URL found for chain ID {chain_id}")
        
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to RPC at {rpc_url}")
    
    def get_transaction(self, tx_hash: str) -> Dict[str, Any]:
        """
        Fetch transaction details from the node.
        
        Args:
            tx_hash: The transaction hash to fetch
            
        Returns:
            Dictionary containing transaction details
            
        Raises:
            TransactionNotFound: If transaction is not found
        """
        try:
            tx = self.w3.eth.get_transaction(tx_hash)
            tx_receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            
            # Convert to dictionary and handle bytes/hex conversions
            tx_dict = self._format_transaction(tx, tx_receipt)
            
            return tx_dict
            
        except TransactionNotFound:
            raise TransactionNotFound(f"Transaction {tx_hash} not found on chain {self.chain_id}")
    
    def get_block(self, block_number: int) -> Dict[str, Any]:
        """
        Fetch block details.
        
        Args:
            block_number: The block number to fetch
            
        Returns:
            Dictionary containing block details
            
        Raises:
            BlockNotFound: If block is not found
        """
        try:
            block = self.w3.eth.get_block(block_number)
            
            return {
                "number": block.number,
                "hash": block.hash.hex(),
                "timestamp": block.timestamp,
                "gasLimit": block.gasLimit,
                "gasUsed": block.gasUsed,
            }
        except BlockNotFound:
            raise BlockNotFound(f"Block {block_number} not found on chain {self.chain_id}")
    
    @staticmethod
    def _format_transaction(tx: TxData, tx_receipt: TxReceipt) -> Dict[str, Any]:
        """
        Format Web3 transaction and receipt into a dictionary.
        
        Args:
            tx: Web3 transaction object
            tx_receipt: Web3 transaction receipt object
            
        Returns:
            Formatted transaction dictionary
        """
        def _safe_hex(value: Union[bytes, int, None]) -> Optional[str]:
            """Safely convert value to hex string."""
            if value is None:
                return None
            if hasattr(value, 'hex'):
                return value.hex()
            return str(value)
        
        def _safe_getattr(obj: Any, attr: str, default: Any = None) -> Optional[Any]:
            """Safely get attribute with default."""
            return getattr(obj, attr, default) if hasattr(obj, attr) else default
        
        return {
            "hash": _safe_hex(tx.hash),
            "blockNumber": tx.blockNumber,
            "blockHash": _safe_hex(tx.blockHash),
            "transactionIndex": tx.transactionIndex,
            "from": tx["from"],
            "to": tx["to"],
            "value": str(tx.value),
            "gas": tx.gas,
            "gasPrice": _safe_hex(tx.gasPrice) if tx.gasPrice else None,
            "maxFeePerGas": _safe_hex(_safe_getattr(tx, "maxFeePerGas")),
            "maxPriorityFeePerGas": _safe_hex(_safe_getattr(tx, "maxPriorityFeePerGas")),
            "input": _safe_hex(tx.input) if tx.input else "0x",
            "nonce": tx.nonce,
            "chainId": tx.chainId,
            "receipt": {
                "status": tx_receipt.status,
                "gasUsed": tx_receipt.gasUsed,
                "effectiveGasPrice": _safe_hex(_safe_getattr(tx_receipt, "effectiveGasPrice")),
                "logs": [
                    {
                        "address": log.address,
                        "topics": [_safe_hex(topic) for topic in log.topics],
                        "data": _safe_hex(log.data),
                    }
                    for log in tx_receipt.logs
                ],
            },
        }

