import json
import os
from channels.generic.websocket import AsyncWebsocketConsumer
from openai import OpenAI
from dotenv import load_dotenv

# Load .env file
load_dotenv()
 
# Create OpenAI client ONCE 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class HikingCopilotConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.trail_id = self.scope["url_route"]["kwargs"]["trail_id"]
        self.room_group_name = f"copilot_{self.trail_id}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"🔥 COPILOT CONNECTED for trail {self.trail_id}")

        # Send welcome message
        await self.send(text_data=json.dumps({
            "ai": "Hiking Copilot online. How can I help you?"
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(" COPILOT DISCONNECTED !!!")

    async def receive(self, text_data):
        data = json.loads(text_data)
        user_message = data.get("message", "")

        ai_reply = await self.get_ai_response(user_message)

        await self.send(text_data=json.dumps({
            "ai": ai_reply
        }))

    async def get_ai_response(self, prompt):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a hiking safety AI copilot."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4
            )
            return response.choices[0].message.content

        except Exception as e:
            print("OpenAI Error:", e)
            return "⚠️ Copilot is temporarily unavailable."
