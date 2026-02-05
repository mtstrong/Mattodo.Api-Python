from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import List
from app.models import TodoTask
from app.services import TodoTaskService
from app.database import DatabaseFactory, DatabaseInitializer
from pydantic import ValidationError


# Global service instance
todo_service: TodoTaskService = None
db_factory: DatabaseFactory = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global db_factory, todo_service
    db_factory = DatabaseFactory("tasks.db")
    db_initializer = DatabaseInitializer(db_factory)
    await db_initializer.initialize()
    todo_service = TodoTaskService(db_factory)
    yield
    # Shutdown (if needed)


app = FastAPI(
    title="Mattodo API",
    description="A minimal Python FastAPI Todo application",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/", tags=["ForTheLulz"])
async def root():
    return {"message": "Hello World!"}


@app.post("/tasks", response_model=TodoTask, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
async def create_todo_task(task: TodoTask):
    try:
        created = await todo_service.create_todo_task(task)
        if not created:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A task with this id already exists"
            )
        return task
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.errors()
        )


@app.get("/tasks", response_model=List[TodoTask], tags=["Tasks"])
async def get_all_todo_tasks():
    tasks = await todo_service.get_all_todo_tasks()
    return tasks


@app.get("/tasks/{task_id}", response_model=TodoTask, tags=["Tasks"])
async def get_todo_task_by_id(task_id: str):
    task = await todo_service.get_todo_task_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task


@app.put("/tasks/{task_id}", response_model=TodoTask, tags=["Tasks"])
async def update_todo_task(task_id: str, task: TodoTask):
    task.id = task_id
    try:
        updated = await todo_service.update_todo_task(task)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        return task
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=e.errors()
        )


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
async def delete_todo_task(task_id: str):
    deleted = await todo_service.delete_todo_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return None
