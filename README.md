# Mobile Coverage Checker

A web application to check mobile network coverage for addresses in France. The application displays coverage information for Orange, SFR, Bouygues, and Free across 2G, 3G, and 4G technologies.

## Tech Stack

- **Backend**: FastAPI with UV package manager
- **Frontend**: Angular with TypeScript
- **Deployment**: Docker & Docker Compose

## Prerequisites

### For Docker Compose
- Docker
- Docker Compose

### For Local Development
- Python 3.13+
- [UV](https://github.com/astral-sh/uv) (Python package manager)
- Node.js 20+
- npm

## Running with Docker Compose

The easiest way to run the entire application:

```bash
# Build and start both frontend and backend
docker-compose up --build
```

The services will be available at:
- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Running Locally

### Backend

```bash
# Navigate to backend directory
cd backend

# Install UV if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv sync

# Run the development server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at:
- **API**: http://localhost:8000
- **Interactive API docs**: http://localhost:8000/docs

### Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run the development server
ng start
```

The frontend will be available at http://localhost:4200

## API Endpoints

### GET `/api/coverage`
Check coverage for a single address.

**Query Parameters:**
- `address` (string): The address to check

**Response:**
```json
{
  "Orange": {
    "2G": true,
    "3G": true,
    "4G": true
  },
  "SFR": {
    "2G": true,
    "3G": true,
    "4G": false
  },
  "Bouygues": {
    "2G": false,
    "3G": true,
    "4G": true
  },
  "Free": {
    "2G": false,
    "3G": false,
    "4G": true
  }
}
```

### POST `/api/coverage`
Check coverage for multiple addresses.

**Request Body:**
```json
{
  "addresses": ["address1", "address2"]
}
```

**Response:**
```json
{
  "results": {
    "address1": { /* coverage data */ },
    "address2": { /* coverage data */ }
  }
}
```