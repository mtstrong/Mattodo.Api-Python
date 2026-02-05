import aiosqlite
from typing import Optional


class DatabaseFactory:
    def __init__(self, connection_string: str):
        self.connection_string = connection_string

    async def create_connection(self) -> aiosqlite.Connection:
        return await aiosqlite.connect(self.connection_string)


class DatabaseInitializer:
    def __init__(self, db_factory: DatabaseFactory):
        self.db_factory = db_factory

    async def initialize(self):
        conn = await self.db_factory.create_connection()
        try:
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
        finally:
            await conn.close()
