from fastapi import FastAPI
from pydantic import EmailStr, BaseModel
import uvicorn
import re
from contextlib import asynccontextmanager

from items_view import router as items_router
from users.views import router as users_router
from core.models import Base, db_helper

from api_v1 import router as router_v1

from core.config import settings

from fastapi.staticfiles import StaticFiles


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)
# app.include_router(items_router)
# app.include_router(users_router)
app.include_router(router_v1, prefix=settings.api_v1_prefix)

# app.mount("/", StaticFiles(directory="static", html=True), name="static")

#
# @app.get("/")
# def hello_index():
#     return {"message": "Hello Index"}
#
#
# @app.get("/hello/")
# def hello(name: str = "nobody"):
#     name = re.sub(r"[^\w\s]", "", name)
#     name = re.sub(r"\s+", " ", name)
#     name = name.strip().title()
#
#     return {
#         "message": f"Hello {name}",
#     }


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True, reload_delay=1.0)
