from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.resume import router
from routers.optimizer import router as optimizer_router

app = FastAPI(title="Resume Builder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(optimizer_router)

@app.get("/health")
async def health():
    return {"status": "ok"}
