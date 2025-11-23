# 🔍 Transaction Analyzer

> **Transform complex Ethereum transactions into plain English explanations**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**Transaction Analyzer** is an open-source Python tool that interprets Ethereum transactions in plain English by analyzing transaction details, emulating execution via Tenderly, and using AI (OpenRouter) to generate human-readable explanations.

## ✨ Features

- 🔍 **Multi-Chain Support**: Fetch transaction details from any EVM-compatible chain
- 🧪 **Accurate Simulation**: Emulate transaction execution using Tenderly at specific block numbers
- 🤖 **AI-Powered Analysis**: Generate human-readable explanations using OpenRouter AI
- ⚙️ **Flexible Configuration**: Customizable chain ID to RPC endpoint mapping
- 📚 **Well-Documented**: Comprehensive documentation and type-safe codebase
- 🧪 **Tested**: Full test suite with canonical comparison
- 🚀 **Production Ready**: FastAPI server with auto-generated docs and Docker support

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/feliam/evvm_analyzer.git
cd tx_analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Configuration

1. **Copy the environment template:**
   ```bash
   cp env.example .env
   ```

2. **Edit `.env` and add your API keys:**
   ```env
   # Tenderly Configuration
   TENDERLY_ACCESS_KEY=your_tenderly_access_key_here
   TENDERLY_PROJECT_SLUG=your_project_slug_here
   TENDERLY_USERNAME=your_username_here

   # OpenRouter Configuration (OpenRouter accepts OpenAI API keys)
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   # OR use OpenAI API key
   # OPENAI_API_KEY=your_openai_api_key_here

   # Optional: Custom RPC endpoints
   # CUSTOM_RPCS=1:https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY,137:https://polygon-rpc.com
   ```

3. **Get API Keys:**
   - **Tenderly**: Sign up at [tenderly.co](https://tenderly.co) → Dashboard → Account Settings → Access Tokens
   - **OpenRouter**: Sign up at [openrouter.ai](https://openrouter.ai) → API Keys

### Usage

#### Command Line

```bash
# Analyze a transaction
python -m tx_analyzer.main --chain-id 1 --tx-hash 0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819

# With specific block number
python -m tx_analyzer.main --chain-id 1 --tx-hash 0x... --block-number 18500000

# JSON output
python -m tx_analyzer.main --chain-id 1 --tx-hash 0x... --output json

# Example: Analyze a preRegistrationUsername transaction on Sepolia (EVVM Name Service)
python3 -m tx_analyzer.main --chain-id 11155111 --tx-hash 0x28b877c2be8bfb743c80274a4b18984b25c0c68269879c4c0045c747cce2d8eb
```

#### Python API

```python
from tx_analyzer import analyze_transaction

# Analyze a transaction
result = analyze_transaction(
    chain_id=1,  # Ethereum mainnet
    tx_hash="0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
)

# Print the interpretation
print(result["interpretation"])

# Access detailed information
tx = result["transaction"]
print(f"From: {tx['from']}")
print(f"To: {tx.get('to', 'Contract Creation')}")
print(f"Value: {tx['value']} wei")
print(f"Gas Used: {tx['receipt']['gasUsed']}")
print(f"Status: {'Success' if tx['receipt']['status'] == 1 else 'Failed'}")

# Access simulation results
simulation = result["simulation"]
print(f"Simulation successful: {simulation is not None}")
```

## 📖 How It Works

Transaction Analyzer follows a three-step process to provide comprehensive transaction analysis:

```
┌─────────────────┐
│  Transaction    │
│     Hash        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  1. Fetch from   │─────▶│  RPC Node        │
│     RPC Node     │      │  (Web3.py)       │
└────────┬────────┘      └──────────────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  2. Simulate     │─────▶│  Tenderly API     │
│     Execution    │      │  (Emulation)      │
└────────┬────────┘      └──────────────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  3. Generate AI  │─────▶│  OpenRouter API   │
│  Interpretation │      │  (GPT-4o-mini)    │
└────────┬────────┘      └──────────────────┘
         │
         ▼
┌─────────────────┐
│  Plain English  │
│  Explanation    │
└─────────────────┘
```

### Step-by-Step Process

1. **Fetch Transaction**: Retrieves complete transaction details from the blockchain RPC node, including receipt, logs, and gas information.

2. **Emulate Execution**: Uses Tenderly's simulation API to replay the transaction at the specific block, capturing execution traces and state changes.

3. **AI Interpretation**: Sends transaction data and simulation results to OpenRouter AI, which generates a clear, human-readable explanation of what the transaction did.

4. **Return Result**: Provides a structured response with the original transaction data, simulation results, and AI-generated interpretation.

## 🌐 Supported Chains

The tool includes default RPC endpoints for major EVM chains:

| Chain | Chain ID | Network |
|-------|----------|---------|
| Ethereum | 1 | Mainnet |
| Goerli | 5 | Testnet |
| Optimism | 10 | Mainnet |
| BSC | 56 | Mainnet |
| Polygon | 137 | Mainnet |
| Arbitrum | 42161 | Mainnet |
| Avalanche | 43114 | Mainnet |
| Base | 8453 | Mainnet |

You can add custom RPC endpoints via the `CUSTOM_RPCS` environment variable:

```env
CUSTOM_RPCS=1:https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY,137:https://polygon-rpc.com
```

## 📁 Project Structure

```
tx_analyzer/
├── tx_analyzer/              # Main package
│   ├── __init__.py           # Package exports
│   ├── analyzer.py           # Main orchestration logic
│   ├── config.py             # Configuration management
│   ├── rpc_client.py         # Blockchain RPC interaction
│   ├── tenderly_client.py    # Tenderly emulation
│   ├── openrouter_client.py  # OpenRouter AI integration
│   └── main.py               # CLI entry point
├── tests/                    # Test suite
│   ├── __init__.py
│   ├── test_transaction_analyzer.py
│   └── README.md
├── README.md                 # This file
├── ARCHITECTURE.md           # System design documentation
├── CONTRIBUTING.md           # Contribution guidelines
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependencies
├── pyproject.toml           # Package configuration
├── env.example              # Environment variables template
└── .gitignore              # Git ignore rules
```

## 🧪 Testing

The project includes a comprehensive test suite with canonical comparison:

```bash
# Run all tests
pytest

# Run with verbose output (see interpretation comparisons)
pytest -v -s

# Run with coverage report
pytest --cov=tx_analyzer --cov-report=html

# Run specific test
pytest tests/test_transaction_analyzer.py::test_transaction_analyzer_full_flow -v -s
```

### Test Features

- ✅ **Full Flow Testing**: Tests complete RPC → Tenderly → OpenRouter pipeline
- ✅ **Canonical Comparison**: Makes a second LLM call for reference interpretation
- ✅ **Similarity Scoring**: Compares key terms between interpretations
- ✅ **Data Validation**: Ensures all required fields are present and correctly formatted

## 🛠️ Development

### Setup Development Environment

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Install pre-commit hooks (if configured)
pre-commit install
```

### Code Quality

```bash
# Format code
black tx_analyzer/ tests/

# Type checking
mypy tx_analyzer/

# Linting
flake8 tx_analyzer/ tests/
```

### Running Tests

See the [Testing](#-testing) section above.

## 📚 API Reference

### `analyze_transaction()`

Main function to analyze a transaction.

**Parameters:**
- `chain_id` (int): The chain ID where the transaction exists
- `tx_hash` (str): The transaction hash to analyze (must start with "0x")
- `block_number` (Optional[int]): Block number to simulate at (defaults to transaction's block)

**Returns:**
```python
{
    "transaction": {
        "hash": str,
        "from": str,
        "to": Optional[str],
        "value": str,
        "gas": int,
        "input": str,
        "receipt": {
            "status": int,
            "gasUsed": int,
            "logs": List[Dict]
        },
        # ... more fields
    },
    "simulation": Dict[str, Any],  # Tenderly simulation results
    "interpretation": str,          # AI-generated explanation
    "chain_id": int,
    "tx_hash": str,
    "block_number": int
}
```

**Raises:**
- `ValueError`: If chain_id or tx_hash is invalid, or if API keys are missing
- `ConnectionError`: If RPC connection fails
- `requests.RequestException`: If Tenderly or OpenRouter API calls fail

**Example:**
```python
from tx_analyzer import analyze_transaction

result = analyze_transaction(
    chain_id=1,
    tx_hash="0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
)

print(result["interpretation"])
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TENDERLY_ACCESS_KEY` | Yes | Tenderly API access key |
| `TENDERLY_PROJECT_SLUG` | Yes | Tenderly project slug |
| `TENDERLY_USERNAME` | Yes | Tenderly username |
| `OPENROUTER_API_KEY` | Yes* | OpenRouter API key |
| `OPENAI_API_KEY` | Yes* | OpenAI API key (alternative to OpenRouter) |
| `CUSTOM_RPCS` | No | Custom RPC endpoints (format: `chain_id:url,chain_id:url`) |

*Either `OPENROUTER_API_KEY` or `OPENAI_API_KEY` is required.

## 🐛 Troubleshooting

### Common Issues

#### "Tenderly configuration incomplete"
- Ensure all three Tenderly environment variables are set in `.env`
- Verify the values don't have extra quotes or spaces
- Check that the project slug matches your Tenderly dashboard

#### "From address not valid" (Tenderly)
- Verify your API key has "Simulate" permissions in Tenderly Dashboard
- Check if your project has address restrictions or whitelists
- Try creating a new Tenderly project

#### "OpenRouter API key not found"
- Set either `OPENROUTER_API_KEY` or `OPENAI_API_KEY` in `.env`
- OpenRouter accepts OpenAI API keys, so you can use either

#### "No RPC URL found for chain ID"
- Add the chain to `CUSTOM_RPCS` in `.env`
- Or update `DEFAULT_RPC_MAPPING` in `config.py`

#### Connection errors
- Verify your internet connection
- Check if the RPC endpoint is accessible
- Some RPC endpoints may have rate limits

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Tenderly](https://tenderly.co) for transaction simulation capabilities
- [OpenRouter](https://openrouter.ai) for AI model access
- [Web3.py](https://web3py.readthedocs.io/) for Ethereum interaction
- The Ethereum community for inspiration and support

## 🚀 API Server

Transaction Analyzer includes a FastAPI server with automatic API documentation.

### Running the Server

#### Development Mode

```bash
# Using the run script
python run_server.py

# Or using uvicorn directly
uvicorn tx_analyzer.api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc

#### Docker

```bash
# Build and run with Docker
docker build -t tx-analyzer .
docker run -p 8000:8000 --env-file .env tx-analyzer

# Or use docker-compose
docker-compose up -d
```

### API Endpoints

#### `GET /`
Root endpoint with API information.

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

#### `POST /analyze`
Analyze a transaction (JSON body).

**Request:**
```json
{
  "chain_id": 1,
  "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819",
  "block_number": null
}
```

**Response:**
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

#### `GET /analyze`
Analyze a transaction (query parameters).

**Example:**
```
GET /analyze?chain_id=1&tx_hash=0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819
```

### API Usage Examples

#### Using cURL

```bash
# POST request
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "chain_id": 1,
    "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
  }'

# GET request
curl "http://localhost:8000/analyze?chain_id=1&tx_hash=0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
```

#### Using Python

```python
import requests

# POST request
response = requests.post(
    "http://localhost:8000/analyze",
    json={
        "chain_id": 1,
        "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
    }
)
result = response.json()
print(result["interpretation"])

# GET request
response = requests.get(
    "http://localhost:8000/analyze",
    params={
        "chain_id": 1,
        "tx_hash": "0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819"
    }
)
result = response.json()
print(result["interpretation"])
```

#### Using JavaScript/TypeScript

```javascript
// POST request
const response = await fetch('http://localhost:8000/analyze', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    chain_id: 1,
    tx_hash: '0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819'
  })
});

const result = await response.json();
console.log(result.interpretation);
```

### Docker Deployment

#### Build Image

```bash
docker build -t tx-analyzer:latest .
```

#### Run Container

```bash
docker run -d \
  --name tx-analyzer \
  -p 8000:8000 \
  --env-file .env \
  tx-analyzer:latest
```

#### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🌐 API Server

The project includes a FastAPI REST API server with automatic interactive documentation.

### Quick Start

```bash
# Run the API server
python run_server.py

# Or use uvicorn directly
uvicorn tx_analyzer.api:app --reload --host 0.0.0.0 --port 8000
```

### Access Points

- **API**: http://localhost:8000
- **Interactive Docs (Swagger)**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Docker Deployment

```bash
# Using Docker Compose
docker-compose up -d

# Or build and run manually
docker build -t tx-analyzer .
docker run -p 8000:8000 --env-file .env tx-analyzer
```

See [README_API.md](README_API.md) for complete API documentation with examples.

## 🗺️ Roadmap

- [x] FastAPI integration for REST API
- [ ] Support for batch transaction analysis
- [ ] Caching layer for frequently analyzed transactions
- [ ] Additional AI model options and configurations
- [ ] WebSocket support for real-time analysis
- [ ] Transaction comparison and diff analysis
- [ ] Support for more blockchain networks
- [ ] CLI improvements (interactive mode, history)

## 📞 Support

- 📖 [Documentation](ARCHITECTURE.md)
- 🐛 [Issue Tracker](https://github.com/your-org/tx_analyzer/issues)
- 💬 [Discussions](https://github.com/your-org/tx_analyzer/discussions)

---

**Made with ❤️ for the Ethereum community**
