from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routers import generation_router, upload_router


app = FastAPI(title="Astronova API", version="1.0.0")

app.add_middleware(
  CORSMiddleware,
  allow_origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000",
  ],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

# Serve generated media and other assets under /assets
# So /assets/output/final_video.mp4 maps to backend/assets/output/final_video.mp4
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

app.include_router(generation_router)
app.include_router(upload_router)