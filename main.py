from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routes import text_routes, image_routes, audio_routes, sse_routes, websocket_routes
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("HappyChild-AI")

app = FastAPI(
    title="HappyChild - AI Guardian",
    description="Real-time child safety monitoring system powered by AI analysis (Text, Image, Audio) and SSE/WebSockets.",
    version="1.0.0"
)

# Register API Routers
app.include_router(text_routes.router, prefix="/analyze/text")
app.include_router(image_routes.router, prefix="/analyze/image")
app.include_router(audio_routes.router, prefix="/analyze/audio")
app.include_router(sse_routes.router, prefix="/alerts")
app.include_router(websocket_routes.router, prefix="/ws/alerts")

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
os.makedirs("static/uploads", exist_ok=True)

# Mount static directory to serve assets and uploaded files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    # Serve the main dashboard file directly at the root URL
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "message": "HappyChild AI Guardian API is running!",
        "dashboard_info": "Place index.html inside the static/ folder to serve it as a home dashboard."
    }
