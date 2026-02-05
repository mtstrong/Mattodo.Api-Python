import pytest
from datetime import datetime
from app.models import TodoTask
from pydantic import ValidationError


class TestTodoTaskModel:
    def test_valid_todo_task(self):
        """Test creating a valid TodoTask"""
        task = TodoTask(
            id="test-id",
            title="Test Task",
            details="Test Details",
            author="Test Author",
            started=datetime(2024, 1, 1),
            completed=datetime(2024, 1, 2),
            last_modified=datetime.utcnow()
        )
        
        assert task.title == "Test Task"
        assert task.details == "Test Details"
        assert task.author == "Test Author"
        assert task.started == datetime(2024, 1, 1)
        assert task.completed == datetime(2024, 1, 2)

    def test_todo_task_empty_title(self):
        """Test that empty title raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            TodoTask(
                id="test-id",
                title="",
                details="Test Details",
                author="Test Author",
                started=datetime(2024, 1, 1),
                completed=datetime(2024, 1, 2)
            )
        
        errors = exc_info.value.errors()
        assert any(e['loc'] == ('title',) for e in errors)

    def test_todo_task_empty_details(self):
        """Test that empty details raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            TodoTask(
                id="test-id",
                title="Test Task",
                details="",
                author="Test Author",
                started=datetime(2024, 1, 1),
                completed=datetime(2024, 1, 2)
            )
        
        errors = exc_info.value.errors()
        assert any(e['loc'] == ('details',) for e in errors)

    def test_todo_task_empty_author(self):
        """Test that empty author raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            TodoTask(
                id="test-id",
                title="Test Task",
                details="Test Details",
                author="",
                started=datetime(2024, 1, 1),
                completed=datetime(2024, 1, 2)
            )
        
        errors = exc_info.value.errors()
        assert any(e['loc'] == ('author',) for e in errors)

    def test_todo_task_completed_before_started(self):
        """Test that completed before started raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            TodoTask(
                id="test-id",
                title="Test Task",
                details="Test Details",
                author="Test Author",
                started=datetime(2024, 1, 2),
                completed=datetime(2024, 1, 1)
            )
        
        errors = exc_info.value.errors()
        assert any('Completed date must be after started date' in str(e) for e in errors)
