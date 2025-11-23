"""
Tenderly client for transaction emulation.
"""

from typing import Dict, Any, Optional
import requests
from web3 import Web3

from tx_analyzer.config import get_tenderly_config


class TenderlyClient:
    """Client for interacting with Tenderly API for transaction emulation."""
    
    def __init__(self):
        """Initialize Tenderly client with configuration from environment."""
        config = get_tenderly_config()
        self.access_key = config["access_key"].strip('"\'')  # Remove quotes if present
        self.project_slug = config["project_slug"].strip('"\'')
        self.username = config["username"].strip('"\'')
        
        if not all([self.access_key, self.project_slug, self.username]):
            raise ValueError(
                "Tenderly configuration incomplete. Please set TENDERLY_ACCESS_KEY, "
                "TENDERLY_PROJECT_SLUG, and TENDERLY_USERNAME in your .env file"
            )
                
        self.base_url = "https://api.tenderly.co/api/v1"
        self.headers = {
            "X-Access-Key": self.access_key,
            "Content-Type": "application/json",
        }
    
    def simulate_transaction(
        self,
        chain_id: int,
        tx_hash: str,
        block_number: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Simulate a transaction using Tenderly by transaction hash.
        
        Note: This method attempts to simulate by hash. If that fails,
        you should fetch the transaction details first and use
        simulate_transaction_at_block instead.
        
        Args:
            chain_id: The chain ID where the transaction exists
            tx_hash: The transaction hash to simulate
            block_number: Optional block number to simulate at
            
        Returns:
            Dictionary containing simulation results
            
        Raises:
            requests.RequestException: If the API request fails
        """
        url = f"{self.base_url}/account/{self.username}/project/{self.project_slug}/simulate"
        
        payload = {
            "network_id": str(chain_id),
            "tx_hash": tx_hash,
            "save": False,
        }
        
        if block_number is not None:
            payload["block_number"] = block_number
        
        try:
            response = requests.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise requests.RequestException(
                f"Failed to simulate transaction {tx_hash}: {str(e)}"
            ) from e
    
    def simulate_transaction_at_block(
        self,
        chain_id: int,
        tx_data: Dict[str, Any],
        block_number: int,
    ) -> Dict[str, Any]:
        """
        Simulate a transaction at a specific block number.
        
        Args:
            chain_id: The chain ID
            tx_data: Transaction data dictionary
            block_number: Block number to simulate at
            
        Returns:
            Dictionary containing simulation results
        """
        url = f"{self.base_url}/account/{self.username}/project/{self.project_slug}/simulate"
        
        # Validate and format addresses
        from_address = self._validate_and_checksum_address(tx_data["from"], "from")
        
        # Build transaction object for Tenderly
        # IMPORTANT: 'from' must be a separate field in the payload, NOT inside transaction object
        transaction = self._build_transaction_payload(tx_data)
        
        # IMPORTANT: 'from' must be at the payload level, not inside transaction
        payload = {
            "network_id": str(chain_id),
            "from": from_address,  # Separate field at payload level
            "transaction": transaction,
            "block_number": block_number,
            "save": False,
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_simulation_error(response, url)
            raise requests.RequestException(error_msg) from e
        except requests.exceptions.RequestException as e:
            raise requests.RequestException(
                f"Failed to simulate transaction at block {block_number}: {str(e)}"
            ) from e
    
    @staticmethod
    def _validate_and_checksum_address(address: str, field_name: str) -> str:
        """
        Validate and convert address to checksummed format.
        
        Args:
            address: Ethereum address string
            field_name: Name of the field for error messages
            
        Returns:
            Checksummed address
            
        Raises:
            ValueError: If address is invalid
        """
        if not isinstance(address, str) or not address.startswith("0x"):
            raise ValueError(f"Invalid {field_name} address format: {address}")
        
        try:
            checksummed = Web3.to_checksum_address(address)
            if not Web3.is_address(checksummed):
                raise ValueError(f"Invalid Ethereum address: {address}")
            return checksummed
        except Exception as e:
            raise ValueError(f"Failed to validate {field_name} address {address}: {str(e)}") from e
    
    @staticmethod
    def _build_transaction_payload(tx_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build transaction payload for Tenderly API.
        
        Args:
            tx_data: Transaction data dictionary
            
        Returns:
            Transaction payload dictionary
        """
        transaction = {
            "input": tx_data["input"],
            "gas": tx_data["gas"],
            "value": hex(int(tx_data["value"])),
        }
        
        # Add 'to' field if it's not a contract creation
        if tx_data.get("to"):
            to_address = TenderlyClient._validate_and_checksum_address(tx_data["to"], "to")
            transaction["to"] = to_address
        
        # Handle gas price (EIP-1559 or legacy)
        gas_price = tx_data.get("maxFeePerGas") or tx_data.get("gasPrice")
        if gas_price:
            transaction["gas_price"] = int(gas_price)
        
        return transaction
    
    def _handle_simulation_error(self, response: requests.Response, url: str) -> str:
        """
        Handle and format simulation error messages.
        
        Args:
            response: HTTP response object
            url: Request URL
            
        Returns:
            Formatted error message
        """
        error_msg = f"Tenderly API error ({response.status_code}): {response.text}"
        
        if response.status_code == 400:
            if "From address not valid" in response.text:
                error_msg += self._format_configuration_error()
            else:
                error_msg += self._format_validation_error(response)
        elif response.status_code == 404:
            error_msg += f"\n\nPossible issues:"
            error_msg += f"\n- Project slug '{self.project_slug}' not found"
            error_msg += f"\n- Username '{self.username}' incorrect"
            error_msg += f"\n- URL: {url}"
        
        return error_msg
    
    def _format_configuration_error(self) -> str:
        """Format configuration error message."""
        return (
            f"\n\n⚠️  TENDERLY CONFIGURATION ISSUE DETECTED"
            f"\n\nThis error typically indicates a Tenderly project/API key configuration issue,"
            f"\nnot a problem with the address format. Please check:"
            f"\n\n1. API Key Permissions:"
            f"\n   - Go to Tenderly Dashboard → Account Settings → Access Tokens"
            f"\n   - Verify your API key has 'Simulate' permissions enabled"
            f"\n\n2. Project Settings:"
            f"\n   - Check if your project has address restrictions or whitelists"
            f"\n   - Verify project slug '{self.project_slug}' is correct"
            f"\n   - URL: https://dashboard.tenderly.co/{self.username}/{self.project_slug}"
            f"\n\n3. Try creating a new Tenderly project and use that project slug"
        )
    
    def _format_validation_error(self, response: requests.Response) -> str:
        """Format validation error message."""
        return f"\n\nValidation error. Response: {response.text[:200]}"

