"""
FastAPI server for transaction analyzer.

Provides REST API endpoints for analyzing Ethereum transactions with automatic
documentation at /docs and /redoc.
"""

from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from tx_analyzer.analyzer import analyze_transaction

# Initialize FastAPI app with comprehensive metadata
app = FastAPI(
    title="Transaction Analyzer API",
    description="""
    **Transaction Analyzer API** - Transform complex Ethereum transactions into plain English explanations.
    
    This API provides endpoints to:
    * Analyze Ethereum transactions from any EVM-compatible chain
    * Get human-readable explanations powered by AI
    * Access transaction details and simulation results
    
    ## How It Works
    
    1. **Fetch**: Retrieves transaction details from blockchain RPC nodes
    2. **Simulate**: Emulates transaction execution using Tenderly
    3. **Interpret**: Generates AI-powered explanations using OpenRouter
    
    ## Authentication
    
    Currently, no authentication is required. API keys for Tenderly and OpenRouter
    must be configured server-side via environment variables.
    
    ## Rate Limiting
    
    Rate limiting may be applied in production. Check response headers for rate limit information.
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "Transaction Analyzer",
        "url": "https://github.com/your-org/tx_analyzer",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ContractOverride(BaseModel):
    """Model for contract state override parameters."""
    
    storage: Optional[Dict[str, str]] = Field(
        None,
        description="Storage slot overrides (slot -> value mapping, both hex strings)"
    )
    code: Optional[str] = Field(
        None,
        description="Contract bytecode override (hex string starting with 0x)"
    )
    balance: Optional[str] = Field(
        None,
        description="Contract balance override (hex string or integer)"
    )


class TransactionAnalysisRequest(BaseModel):
    """Request model for transaction analysis."""
    
    chain_id: int = Field(..., description="Chain ID (e.g., 1 for Ethereum mainnet)", ge=1)
    tx_hash: str = Field(..., description="Transaction hash (must start with 0x)", min_length=66, max_length=66)
    block_number: Optional[int] = Field(None, description="Optional block number to simulate at")
    contract_overrides: Optional[Dict[str, ContractOverride]] = Field(
        None,
        description="Optional contract state overrides. Maps contract addresses to override parameters."
    )
    
    @field_validator("tx_hash")
    @classmethod
    def validate_tx_hash(cls, v: str) -> str:
        """Validate transaction hash format."""
        if not v.startswith("0x"):
            raise ValueError("Transaction hash must start with '0x'")
        if len(v) != 66:
            raise ValueError("Transaction hash must be 66 characters (0x + 64 hex chars)")
        return v
    
    def to_contract_overrides_dict(self) -> Optional[Dict[str, Dict[str, Any]]]:
        """Convert Pydantic model to dictionary format expected by analyzer."""
        if not self.contract_overrides:
            return None
        
        result = {}
        for address, override in self.contract_overrides.items():
            override_dict: Dict[str, Any] = {}
            if override.storage:
                override_dict["storage"] = override.storage
            if override.code:
                override_dict["code"] = override.code
            if override.balance:
                override_dict["balance"] = override.balance
            if override_dict:
                result[address] = override_dict
        
        return result if result else None


class TransactionSummary(BaseModel):
    """Summary of transaction details."""
    
    hash: str
    from_address: str
    to_address: Optional[str] = None
    value: str
    gas_used: int
    status: str
    block_number: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "hash": "0x...",
                "from_address": "0x...",
                "to_address": "0x...",
                "value": "0",
                "gas_used": 41309,
                "status": "Success",
                "block_number": 23858193,
            }
        }


class TransactionAnalysisResponse(BaseModel):
    """Response model for transaction analysis."""
    
    chain_id: int = Field(..., description="Chain ID where the transaction exists")
    tx_hash: str = Field(..., description="Transaction hash")
    block_number: int = Field(..., description="Block number where transaction was included")
    transaction: dict = Field(..., description="Full transaction data from RPC")
    simulation: dict = Field(..., description="Tenderly simulation results")
    interpretation: str = Field(..., description="AI-generated plain English explanation")
    summary: Optional[TransactionSummary] = Field(None, description="Transaction summary")
    
    class Config:
        json_schema_extra = {
            "example": {
                "chain_id": 1,
                "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
                "block_number": 23858193,
                "transaction": {
                    "hash": "2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
                    "from": "0x0445552102d39f831B26098cD9bB556253e94582",
                    "to": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
                    "value": "0",
                    "gas": 84000,
                },
                "simulation": {},
                "interpretation": "This transaction transferred 50 USDT tokens...",
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str
    version: str


class ErrorResponse(BaseModel):
    """Error response model."""
    
    error: str
    detail: Optional[str] = None
    status_code: int = Field(default=400, description="HTTP status code")


@app.get(
    "/",
    tags=["General"],
    summary="API Information",
    description="Get API information and available endpoints",
)
async def root():
    """
    Root endpoint with API information and links to documentation.
    
    Returns basic information about the API including version, description,
    and links to interactive documentation.
    """
    return {
        "name": "Transaction Analyzer API",
        "version": "0.1.0",
        "description": "API for analyzing Ethereum transactions and generating plain English explanations",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json",
            "health": "/health",
            "analyze": "/analyze",
        },
        "features": [
            "Multi-chain support (EVM-compatible)",
            "Tenderly transaction simulation",
            "AI-powered interpretation",
        ],
    }


@app.get(
    "/health",
    tags=["General"],
    response_model=HealthResponse,
    summary="Health Check",
    description="Check API health status",
)
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns the current health status of the API. Use this endpoint
    to verify the service is running and responsive.
    """
    return HealthResponse(status="healthy", version="0.1.0")


@app.post(
    "/analyze",
    tags=["Analysis"],
    response_model=TransactionAnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def analyze_transaction_endpoint(request: TransactionAnalysisRequest):
    """
    Analyze an Ethereum transaction and return a plain English explanation.
    
    This endpoint:
    1. Fetches transaction details from the RPC node
    2. Emulates the transaction using Tenderly
    3. Generates an AI-powered interpretation using OpenRouter
    
    **Example Request:**
    ```json
    {
        "chain_id": 1,
        "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
        "block_number": null
    }
    ```
    
    **Example Response:**
    ```json
    {
        "chain_id": 1,
        "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
        "block_number": 23858193,
        "transaction": {...},
        "simulation": {...},
        "interpretation": "This transaction transferred 50 USDT..."
    }
    ```
    """
    try:
        result = analyze_transaction(
            chain_id=request.chain_id,
            tx_hash=request.tx_hash,
            block_number=request.block_number,
            contract_overrides=request.to_contract_overrides_dict(),
        )
        
        # Create summary
        tx = result["transaction"]
        summary = TransactionSummary(
            hash=tx["hash"],
            from_address=tx["from"],
            to_address=tx.get("to"),
            value=tx["value"],
            gas_used=tx["receipt"]["gasUsed"],
            status="Success" if tx["receipt"]["status"] == 1 else "Failed",
            block_number=tx["blockNumber"],
        )
        
        return TransactionAnalysisResponse(
            chain_id=result["chain_id"],
            tx_hash=result["tx_hash"],
            block_number=result["block_number"],
            transaction=result["transaction"],
            simulation=result["simulation"],
            interpretation=result["interpretation"],
            summary=summary,
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"RPC connection failed: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )


@app.get(
    "/analyze",
    tags=["Analysis"],
    response_model=TransactionAnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def analyze_transaction_get(
    chain_id: int = Query(..., description="Chain ID (e.g., 1 for Ethereum mainnet)", ge=1),
    tx_hash: str = Query(..., description="Transaction hash (must start with 0x)", min_length=66, max_length=66),
    block_number: Optional[int] = Query(None, description="Optional block number to simulate at"),
):
    """
    Analyze an Ethereum transaction (GET endpoint).
    
    Same functionality as POST /analyze but using query parameters.
    Note: Contract overrides are not supported in GET requests due to complexity.
    Use POST /analyze for contract override functionality.
    
    **Example:**
    ```
    GET /analyze?chain_id=1&tx_hash=0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819
    ```
    """
    # Validate tx_hash
    if not tx_hash.startswith("0x"):
        raise HTTPException(status_code=400, detail="Transaction hash must start with '0x'")
    if len(tx_hash) != 66:
        raise HTTPException(status_code=400, detail="Transaction hash must be 66 characters")
    
    try:
        result = analyze_transaction(
            chain_id=chain_id,
            tx_hash=tx_hash,
            block_number=block_number,
            contract_overrides=None,  # GET requests don't support overrides
        )
        
        # Create summary
        tx = result["transaction"]
        summary = TransactionSummary(
            hash=tx["hash"],
            from_address=tx["from"],
            to_address=tx.get("to"),
            value=tx["value"],
            gas_used=tx["receipt"]["gasUsed"],
            status="Success" if tx["receipt"]["status"] == 1 else "Failed",
            block_number=tx["blockNumber"],
        )
        
        return TransactionAnalysisResponse(
            chain_id=result["chain_id"],
            tx_hash=result["tx_hash"],
            block_number=result["block_number"],
            transaction=result["transaction"],
            simulation=result["simulation"],
            interpretation=result["interpretation"],
            summary=summary,
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"RPC connection failed: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

