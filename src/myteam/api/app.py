from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from myteam.api.routes import router
from myteam.database.connection import get_connection
from myteam.database.schema import initialize_database


def create_app(database_path: str | Path = "data/myteam.db") -> FastAPI:
    db_path = Path(database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        with get_connection(db_path) as connection:
            initialize_database(connection)
        yield

    app = FastAPI(
        title="MyTeam API",
        description="Local-first multi-agent engineering coordination platform",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.database_path = db_path
    app.include_router(router)

    return app
