from fastapi import FastAPI, WebSocket, WebSocketException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# CORS для Android-клиента
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Хранилище подключённых клиентов
connected_clients = {}

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await websocket.accept()
    connected_clients[user_id] = websocket
    
    try:
        while True:
            data = await websocket.receive_text()
            # Формат сообщения: "to_user_id:message"
            if ":" in data:
                to_user, message = data.split(":", 1)
                if to_user in connected_clients:
                    await connected_clients[to_user].send_text(f"{user_id}:{message}")
                else:
                    await websocket.send_text("ERROR: User not connected")
            else:
                await websocket.send_text("ERROR: Invalid format")
    except WebSocketException:
        pass
    finally:
        if user_id in connected_clients:
            del connected_clients[user_id]
        await websocket.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
