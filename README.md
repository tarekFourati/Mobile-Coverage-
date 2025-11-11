# Mobile Coverage Checker

A web application to check mobile network coverage for addresses in France. The application displays coverage
information for Orange, SFR, Bouygues, and Free across 2G, 3G, and 4G technologies.

## Tech Stack

- **Backend**: FastAPI with UV package manager
- **Frontend**: Angular with TypeScript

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

# Install extra dependencies for development
uv sync --extra dev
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

## Development

### Backend Testing & Code Quality

The backend includes comprehensive testing and code quality tools.

#### Running Tests

```bash
cd backend

# Run all tests
uv run pytest app/tests/ -v

# Run tests with coverage report
uv run pytest app/tests/ --cov=app --cov-report=term

```

#### Type Checking with MyPy

```bash
uv run mypy app/

```

#### Linting with Pylint

```bash
uv run pylint app/
```

### Frontend Code Quality

#### Linting with ESLint

```bash
cd frontend

npm run lint
```