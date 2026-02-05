import pytest
from httpx import AsyncClient, ASGITransport
from datetime import datetime
from app.main import app
from app.database import DatabaseFactory, DatabaseInitializer
from app.services import TodoTaskService
import tempfile
import os
import aiosqlite


@pytest.fixture
async def test_app():
    """Create a test app with in-memory database"""
    # Create temporary database
    fd, path = tempfile.mkstemp(suffix='.db')
    
    # Initialize database
    conn = await aiosqlite.connect(path)
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS Tasks (
            Id TEXT PRIMARY KEY,
            Title TEXT NOT NULL,
            Details TEXT NOT NULL,
            Author TEXT NOT NULL,
            Started TEXT NOT NULL,
            Completed TEXT NOT NULL,
            LastModified TEXT NOT NULL
        )
    """)
    await conn.commit()
    await conn.close()
    
    # Setup test database
    db_factory = DatabaseFactory(path)
    
    # Override the global service
    import app.main as main_module
    main_module.db_factory = db_factory
    main_module.todo_service = TodoTaskService(db_factory)
    
    yield app
    
    # Cleanup
    os.close(fd)
    try:
        os.unlink(path)
    except:
        pass


@pytest.mark.asyncio
class TestTodoTaskEndpoints:
    async def test_root_endpoint(self, test_app):
        """Test the root endpoint"""
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.get("/")
            
            assert response.status_code == 200
            assert response.json() == {"message": "Hello World!"}

    async def test_create_todo_task_success(self, test_app):
        """Test creating a valid todo task"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.post("/tasks", json=task_data)
            
            assert response.status_code == 201
            data = response.json()
            assert data["title"] == "Test Task"
            assert data["details"] == "Test Details"
            assert data["author"] == "Test Author"
            assert data["id"] != ""

    async def test_create_todo_task_empty_title(self, test_app):
        """Test creating a task with empty title fails"""
        task_data = {
            "id": "",
            "title": "",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.post("/tasks", json=task_data)
            
            assert response.status_code == 422

    async def test_create_todo_task_empty_details(self, test_app):
        """Test creating a task with empty details fails"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.post("/tasks", json=task_data)
            
            assert response.status_code == 422

    async def test_create_todo_task_empty_author(self, test_app):
        """Test creating a task with empty author fails"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "Test Details",
            "author": "",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.post("/tasks", json=task_data)
            
            assert response.status_code == 422

    async def test_create_todo_task_completed_before_started(self, test_app):
        """Test creating a task with completed before started fails"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-02T00:00:00",
            "completed": "2024-01-01T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.post("/tasks", json=task_data)
            
            assert response.status_code == 422

    async def test_get_all_todo_tasks(self, test_app):
        """Test getting all todo tasks"""
        # Create some tasks first
        task_data1 = {
            "id": "",
            "title": "Task 1",
            "details": "Details 1",
            "author": "Author 1",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        task_data2 = {
            "id": "",
            "title": "Task 2",
            "details": "Details 2",
            "author": "Author 2",
            "started": "2024-01-03T00:00:00",
            "completed": "2024-01-04T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            await client.post("/tasks", json=task_data1)
            await client.post("/tasks", json=task_data2)
            
            response = await client.get("/tasks")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2

    async def test_get_todo_task_by_id(self, test_app):
        """Test getting a specific todo task by ID"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            create_response = await client.post("/tasks", json=task_data)
            created_task = create_response.json()
            task_id = created_task["id"]
            
            response = await client.get(f"/tasks/{task_id}")
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == task_id
            assert data["title"] == "Test Task"

    async def test_get_todo_task_by_id_not_found(self, test_app):
        """Test getting a non-existent task returns 404"""
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.get("/tasks/non-existent-id")
            
            assert response.status_code == 404

    async def test_update_todo_task(self, test_app):
        """Test updating a todo task"""
        task_data = {
            "id": "",
            "title": "Original Title",
            "details": "Original Details",
            "author": "Original Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            create_response = await client.post("/tasks", json=task_data)
            created_task = create_response.json()
            task_id = created_task["id"]
            
            updated_data = {
                "id": task_id,
                "title": "Updated Title",
                "details": "Updated Details",
                "author": "Updated Author",
                "started": "2024-01-01T00:00:00",
                "completed": "2024-01-02T00:00:00"
            }
            
            response = await client.put(f"/tasks/{task_id}", json=updated_data)
            
            assert response.status_code == 200
            data = response.json()
            assert data["title"] == "Updated Title"
            assert data["details"] == "Updated Details"

    async def test_update_todo_task_not_found(self, test_app):
        """Test updating a non-existent task returns 404"""
        task_data = {
            "id": "non-existent-id",
            "title": "Test Task",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.put("/tasks/non-existent-id", json=task_data)
            
            assert response.status_code == 404

    async def test_delete_todo_task(self, test_app):
        """Test deleting a todo task"""
        task_data = {
            "id": "",
            "title": "Test Task",
            "details": "Test Details",
            "author": "Test Author",
            "started": "2024-01-01T00:00:00",
            "completed": "2024-01-02T00:00:00"
        }
        
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            create_response = await client.post("/tasks", json=task_data)
            created_task = create_response.json()
            task_id = created_task["id"]
            
            response = await client.delete(f"/tasks/{task_id}")
            
            assert response.status_code == 204
            
            # Verify the task is deleted
            get_response = await client.get(f"/tasks/{task_id}")
            assert get_response.status_code == 404

    async def test_delete_todo_task_not_found(self, test_app):
        """Test deleting a non-existent task returns 404"""
        async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
            response = await client.delete("/tasks/non-existent-id")
            
            assert response.status_code == 404
