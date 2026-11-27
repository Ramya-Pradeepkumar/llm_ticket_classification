from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="Support Ticket Classification")
app.include_router(router)
