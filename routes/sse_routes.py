from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import asyncio
import random
import json

router = APIRouter()

# Queue for manual alerts triggered by text/image/audio models
alerts_queue = []

# Example auto messages to simulate continuous monitoring when idle
alert_messages = [
    "🛡️ AI Guardian monitoring active.",
    "✅ Safety status: Normal.",
    "🔍 Continuous scanning initialized.",
    "🛡️ System heartbeat: Healthy.",
]

async def event_generator():
    count = 0
    while True:
        # Send manual alerts first (if any)
        if alerts_queue:
            alert = alerts_queue.pop(0)
            yield f"data: {json.dumps({'type': 'threat', 'message': alert})}\n\n"
        else:
            # Otherwise send periodic heartbeat / auto message every 10 seconds
            # so we don't spam the UI but keep connection alive
            await asyncio.sleep(8)
            message = random.choice(alert_messages)
            count += 1
            yield f"data: {json.dumps({'type': 'heartbeat', 'message': message, 'count': count})}\n\n"

        await asyncio.sleep(2)

@router.get("/")
async def sse_alerts():
    return StreamingResponse(event_generator(), media_type="text/event-stream")

# Allow other routes to push alerts
def push_alert(message: str):
    alerts_queue.append(message)
    try:
        from routes.websocket_routes import manager
        import asyncio
        loop = asyncio.get_running_loop()
        loop.create_task(manager.broadcast(f"🚨 {message}"))
    except Exception:
        pass

