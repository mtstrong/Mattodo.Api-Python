# Mattodo API - Python Version

A minimal Python FastAPI Todo application ported from the C# version.

## Features

- RESTful API for managing todo tasks
- SQLite database for data persistence
- FastAPI framework with automatic OpenAPI documentation
- Pydantic models for validation
- Docker support

## Requirements

- Python 3.11+
- pip

## Installation

### Local Development

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 7260 --reload
```

### Running Tests

Install test dependencies:
```bash
pip install -r requirements-dev.txt
```

Run all tests:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=app --cov-report=html
```

Run specific test files:
```bash
pytest tests/test_models.py
pytest tests/test_services.py
pytest tests/test_endpoints.py
```

### Docker

Build and run with Docker:
```bash
docker build -t mattodo-python .
docker run -p 7260:7260 mattodo-python
```

Or use docker-compose:
```bash
docker-compose up
```

## API Endpoints

- `GET /` - Hello World endpoint
- `POST /tasks` - Create a new todo task
- `GET /tasks` - Get all todo tasks
- `GET /tasks/{id}` - Get a specific todo task by ID
- `PUT /tasks/{id}` - Update a todo task
- `DELETE /tasks/{id}` - Delete a todo task

## API Documentation

Once the application is running, visit:
- Swagger UI: http://localhost:7260/docs
- ReDoc: http://localhost:7260/redoc

## Todo Task Model

```json
{
  "id": "string",
  "title": "string",
  "details": "string",
  "author": "string",
  "started": "2024-01-01T00:00:00",
  "completed": "2024-01-02T00:00:00",
  "last_modified": "2024-01-01T12:00:00"
}
```

### Validation Rules

- `title` - Required, cannot be empty
- `details` - Required, cannot be empty
- `author` - Required, cannot be empty
- `completed` - Must be after `started` date

## Example Usage

### Create a Task

```bash
curl -X POST http://localhost:7260/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Task",
    "details": "Task details",
    "author": "John Doe",
    "started": "2024-01-01T00:00:00",
    "completed": "2024-01-02T00:00:00"
  }'
```

### Get All Tasks

```bash
curl http://localhost:7260/tasks
```

### Get a Specific Task

```bash
curl http://localhost:7260/tasks/{task-id}
```

### Update a Task

```bash
curl -X PUT http://localhost:7260/tasks/{task-id} \
  -H "Content-Type: application/json" \
  -d '{
    "id": "{task-id}",
    "title": "Updated Task",
    "details": "Updated details",
    "author": "John Doe",
    "started": "2024-01-01T00:00:00",
    "completed": "2024-01-02T00:00:00"
  }'
```

### Delete a Task

```bash
curl -X DELETE http://localhost:7260/tasks/{task-id}
```

## License

MIT
