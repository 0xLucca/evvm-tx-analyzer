# 🚀 Transaction Analyzer API

FastAPI-based REST API for the Transaction Analyzer service.

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Docker Deployment](#docker-deployment)
- [Endpoints](#endpoints)
- [Examples](#examples)
- [Error Handling](#error-handling)

## 🚀 Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python run_server.py

# Or use uvicorn directly
uvicorn tx_analyzer.api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build and run manually
docker build -t tx-analyzer .
docker run -p 8000:8000 --env-file .env tx-analyzer
```

## 📚 API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Both provide:
- Interactive API testing
- Request/response schemas
- Example requests and responses
- Error code documentation

## 🐳 Docker Deployment

### Using Docker Compose

1. **Create `.env` file** with your API keys:
   ```env
   TENDERLY_ACCESS_KEY=your_key
   TENDERLY_PROJECT_SLUG=your_slug
   TENDERLY_USERNAME=your_username
   OPENROUTER_API_KEY=your_key
   ```

2. **Start the service**:
   ```bash
   docker-compose up -d
   ```

3. **Check logs**:
   ```bash
   docker-compose logs -f
   ```

4. **Stop the service**:
   ```bash
   docker-compose down
   ```

### Using Docker Directly

```bash
# Build the image
docker build -t tx-analyzer:latest .

# Run the container
docker run -d \
  --name tx-analyzer-api \
  -p 8000:8000 \
  --env-file .env \
  tx-analyzer:latest

# Check logs
docker logs -f tx-analyzer-api

# Stop and remove
docker stop tx-analyzer-api
docker rm tx-analyzer-api
```

### Docker Image Features

- ✅ Multi-stage build for smaller image size
- ✅ Non-root user for security
- ✅ Health check endpoint
- ✅ Production-ready configuration
- ✅ Optimized layer caching

## 🔌 Endpoints

### `GET /`

Get API information and available endpoints.

**Response:**
```json
{
  "name": "Transaction Analyzer API",
  "version": "0.1.0",
  "description": "API for analyzing Ethereum transactions...",
  "endpoints": {
    "docs": "/docs",
    "redoc": "/redoc",
    "openapi": "/openapi.json",
    "health": "/health",
    "analyze": "/analyze"
  }
}
```

### `GET /health`

Health check endpoint for monitoring.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### `POST /analyze`

Analyze an Ethereum transaction.

**Request Body:**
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
  "transaction": { ... },
  "simulation": { ... },
  "interpretation": "This transaction transferred 50 USDT...",
  "summary": {
    "hash": "...",
    "from_address": "0x...",
    "to_address": "0x...",
    "value": "0",
    "gas_used": 41309,
    "status": "Success",
    "block_number": 23858193
  }
}
```

### `GET /analyze`

Analyze an Ethereum transaction using query parameters.

**Query Parameters:**
- `chain_id` (required): Chain ID (e.g., 1 for Ethereum)
- `tx_hash` (required): Transaction hash (must start with 0x)
- `block_number` (optional): Block number to simulate at

**Example:**
```
GET /analyze?chain_id=1&tx_hash=0x2b447e01c5b573552267212800b6390f408ff700901bb9d89f5451bfa5c4b819
```

## 💡 Examples

### Using cURL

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

### Using Python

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

### Using JavaScript/TypeScript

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

## ⚠️ Error Handling

The API returns standard HTTP status codes:

- **200 OK**: Successful analysis
- **400 Bad Request**: Invalid request parameters
- **503 Service Unavailable**: RPC connection failed
- **500 Internal Server Error**: Analysis failed

**Error Response Format:**
```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common Errors:**

1. **Invalid transaction hash**:
   ```json
   {
     "detail": "Transaction hash must start with '0x'"
   }
   ```

2. **RPC connection failed**:
   ```json
   {
     "detail": "RPC connection failed: Failed to connect to RPC at https://..."
   }
   ```

3. **Missing API keys**:
   ```json
   {
     "detail": "Tenderly configuration incomplete. Please set TENDERLY_ACCESS_KEY..."
   }
   ```

## 🔒 Security Considerations

- **CORS**: Currently allows all origins. Configure `allow_origins` in production.
- **Rate Limiting**: Consider adding rate limiting middleware for production.
- **Authentication**: Add API key authentication for production deployments.
- **Environment Variables**: Never commit `.env` files. Use secrets management.

## 📊 Monitoring

### Health Checks

The `/health` endpoint can be used for:
- Load balancer health checks
- Kubernetes liveness/readiness probes
- Monitoring system checks

### Docker Health Check

The Docker image includes a built-in health check:
```bash
docker inspect --format='{{.State.Health.Status}}' tx-analyzer-api
```

## 🚀 Production Deployment

### Environment Variables

Ensure these are set in production:
- `TENDERLY_ACCESS_KEY`
- `TENDERLY_PROJECT_SLUG`
- `TENDERLY_USERNAME`
- `OPENROUTER_API_KEY` or `OPENAI_API_KEY`
- `CUSTOM_RPCS` (optional)

### Recommended Settings

```bash
# Use multiple workers for production
uvicorn tx_analyzer.api:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker
```

### Reverse Proxy

Use nginx or similar for:
- SSL/TLS termination
- Rate limiting
- Request logging
- Static file serving

## 📝 License

MIT License - see [LICENSE](../LICENSE) file for details.
