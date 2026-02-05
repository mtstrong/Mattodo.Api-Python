import pytest
import pytest_asyncio
from datetime import datetime
from app.models import TodoTask
from app.services import TodoTaskService
from app.database import DatabaseFactory
import os
import tempfile
import aiosqlite


@pytest_asyncio.fixture
async def db_factory():
    """Create a temporary database for testing"""
    fd, path = tempfile.mkstemp(suffix='.db')
    
    # Create connection and initialize database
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
    
    factory = DatabaseFactory(path)
    yield factory
    
    # Cleanup
    os.close(fd)
    try:
        os.unlink(path)
    except:
        pass


@pytest_asyncio.fixture
async def service(db_factory):
    """Create a TodoTaskService with test database"""
    return TodoTaskService(db_factory)


@pytest.mark.asyncio
class TestTodoTaskService:
    async def test_create_todo_task(self, service):
        """Test creating a todo task"""
        task = TodoTask(
            id="",
            title="Test Task",
            details="Test Details",
            author="Test Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        
        result = await service.create_todo_task(task)
        
        assert result is True
        assert task.id != ""
        assert task.last_modified is not None

    async def test_get_todo_task_by_id(self, service):
        """Test retrieving a todo task by ID"""
        # Create a task first
        task = TodoTask(
            id="",
            title="Test Task",
            details="Test Details",
            author="Test Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        await service.create_todo_task(task)
        
        # Retrieve the task
        retrieved_task = await service.get_todo_task_by_id(task.id)
        
        assert retrieved_task is not None
        assert retrieved_task.id == task.id
        assert retrieved_task.title == task.title
        assert retrieved_task.details == task.details
        assert retrieved_task.author == task.author

    async def test_get_todo_task_by_id_not_found(self, service):
        """Test retrieving a non-existent task returns None"""
        retrieved_task = await service.get_todo_task_by_id("non-existent-id")
        
        assert retrieved_task is None

    async def test_get_all_todo_tasks(self, service):
        """Test retrieving all todo tasks"""
        # Create multiple tasks
        task1 = TodoTask(
            id="",
            title="Task 1",
            details="Details 1",
            author="Author 1",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        task2 = TodoTask(
            id="",
            title="Task 2",
            details="Details 2",
            author="Author 2",
            started=datetime(2024, 1, 3),
            completed=datetime(2024, 1, 4)
        )
        
        await service.create_todo_task(task1)
        await service.create_todo_task(task2)
        
        # Retrieve all tasks
        tasks = await service.get_all_todo_tasks()
        
        assert len(tasks) == 2
        assert any(t.title == "Task 1" for t in tasks)
        assert any(t.title == "Task 2" for t in tasks)

    async def test_update_todo_task(self, service):
        """Test updating a todo task"""
        # Create a task first
        task = TodoTask(
            id="",
            title="Original Title",
            details="Original Details",
            author="Original Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        await service.create_todo_task(task)
        original_modified = task.last_modified
        
        # Update the task
        task.title = "Updated Title"
        task.details = "Updated Details"
        result = await service.update_todo_task(task)
        
        assert result is True
        assert task.last_modified > original_modified
        
        # Verify the update
        retrieved_task = await service.get_todo_task_by_id(task.id)
        assert retrieved_task.title == "Updated Title"
        assert retrieved_task.details == "Updated Details"

    async def test_update_todo_task_not_found(self, service):
        """Test updating a non-existent task returns False"""
        task = TodoTask(
            id="non-existent-id",
            title="Test Task",
            details="Test Details",
            author="Test Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        
        result = await service.update_todo_task(task)
        
        assert result is False

    async def test_delete_todo_task(self, service):
        """Test deleting a todo task"""
        # Create a task first
        task = TodoTask(
            id="",
            title="Test Task",
            details="Test Details",
            author="Test Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2)
        )
        await service.create_todo_task(task)
        
        # Delete the task
        result = await service.delete_todo_task(task.id)
        
        assert result is True
        
        # Verify the task is deleted
        retrieved_task = await service.get_todo_task_by_id(task.id)
        assert retrieved_task is None

    async def test_delete_todo_task_not_found(self, service):
        """Test deleting a non-existent task returns False"""
        result = await service.delete_todo_task("non-existent-id")
        
        assert result is False
