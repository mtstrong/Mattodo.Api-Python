from typing import List, Optional
from datetime import datetime
import uuid
from app.models import TodoTask
from app.database import DatabaseFactory


class TodoTaskService:
    def __init__(self, db_factory: DatabaseFactory):
        self.db_factory = db_factory

    async def create_todo_task(self, task: TodoTask) -> bool:
        task.id = str(uuid.uuid4())
        task.last_modified = datetime.utcnow()

        # Check if task with this ID already exists
        existing_task = await self.get_todo_task_by_id(task.id)
        if existing_task:
            return False

        async with await self.db_factory.create_connection() as conn:
            await conn.execute(
                """INSERT INTO Tasks (Id, Title, Details, Author, Started, Completed, LastModified)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (task.id, task.title, task.details, task.author,
                 task.started.isoformat(), task.completed.isoformat(),
                 task.last_modified.isoformat())
            )
            await conn.commit()
            return True

    async def get_todo_task_by_id(self, task_id: str) -> Optional[TodoTask]:
        async with await self.db_factory.create_connection() as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute(
                "SELECT * FROM Tasks WHERE Id = ? LIMIT 1",
                (task_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return TodoTask(
                        id=row['Id'],
                        title=row['Title'],
                        details=row['Details'],
                        author=row['Author'],
                        started=datetime.fromisoformat(row['Started']),
                        completed=datetime.fromisoformat(row['Completed']),
                        last_modified=datetime.fromisoformat(row['LastModified'])
                    )
                return None

    async def get_all_todo_tasks(self) -> List[TodoTask]:
        async with await self.db_factory.create_connection() as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute("SELECT * FROM Tasks") as cursor:
                rows = await cursor.fetchall()
                return [
                    TodoTask(
                        id=row['Id'],
                        title=row['Title'],
                        details=row['Details'],
                        author=row['Author'],
                        started=datetime.fromisoformat(row['Started']),
                        completed=datetime.fromisoformat(row['Completed']),
                        last_modified=datetime.fromisoformat(row['LastModified'])
                    )
                    for row in rows
                ]

    async def update_todo_task(self, task: TodoTask) -> bool:
        existing_task = await self.get_todo_task_by_id(task.id)
        if not existing_task:
            return False

        task.last_modified = datetime.utcnow()

        async with await self.db_factory.create_connection() as conn:
            await conn.execute(
                """UPDATE Tasks SET Title = ?, Details = ?, Author = ?,
                   Started = ?, Completed = ?, LastModified = ?
                   WHERE Id = ?""",
                (task.title, task.details, task.author,
                 task.started.isoformat(), task.completed.isoformat(),
                 task.last_modified.isoformat(), task.id)
            )
            await conn.commit()
            return True

    async def delete_todo_task(self, task_id: str) -> bool:
        async with await self.db_factory.create_connection() as conn:
            cursor = await conn.execute(
                "DELETE FROM Tasks WHERE Id = ?",
                (task_id,)
            )
            await conn.commit()
            return cursor.rowcount > 0


import aiosqlite
