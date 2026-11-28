"""
Mixed Jarvis - CLI & Integration Test Client
Simulates the Android client (Galaxy S26 Ultra) to test end-to-end communication,
autonomous ReAct tool loops, live research publishing, and unified storage scanning.
"""

import sys
import time
import json
import asyncio
import logging
import websockets

from mixed_jarvis.shared.constants import DeviceType, MessageType
from mixed_jarvis.shared.protocol import (
    BaseEnvelope,
    AuthPayload,
    CommandRequestPayload,
    AgentProgressPayload,
    FinalResponsePayload
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TestClient")

JARVIS_SECRET_KEY = "mixed_jarvis_secret_key_2026"
DEFAULT_WS_URL = "ws://127.0.0.1:8000/ws"


async def run_test(prompt: str, ws_url: str = DEFAULT_WS_URL):
    logger.info(f"Connecting to Mixed Jarvis Cloud Relay at {ws_url}...")
    async with websockets.connect(ws_url) as ws:
        # 1. Send Auth Handshake as Android Client
        auth_env = BaseEnvelope(
            message_type=MessageType.AUTH,
            source_device=DeviceType.ANDROID_CLIENT,
            target_device=DeviceType.CLOUD_RELAY,
            payload=AuthPayload(
                token=JARVIS_SECRET_KEY,
                client_id="galaxy_s26_ultra_tester",
                metadata={"model": "Samsung Galaxy S26 Ultra", "os": "Android 16"}
            ).model_dump()
        )
        await ws.send(auth_env.model_dump_json())

        # 2. Wait for Auth ACK
        raw_ack = await ws.recv()
        ack = json.loads(raw_ack)
        logger.info(f"Auth Response: {ack.get('payload')}")

        # 3. Send Command Request
        session_id = f"test_session_{int(time.time())}"
        cmd_env = BaseEnvelope(
            message_type=MessageType.COMMAND_REQUEST,
            source_device=DeviceType.ANDROID_CLIENT,
            target_device=DeviceType.CLOUD_RELAY,
            session_id=session_id,
            payload=CommandRequestPayload(
                session_id=session_id,
                prompt=prompt,
                prefer_frontier=True
            ).model_dump()
        )
        logger.info(f"Sending prompt: {prompt}")
        await ws.send(cmd_env.model_dump_json())

        # 4. Stream responses until FINAL_RESPONSE
        while True:
            raw_msg = await ws.recv()
            data = json.loads(raw_msg)
            msg_type = data.get("message_type")

            if msg_type == MessageType.AGENT_PROGRESS:
                p = data.get("payload", {})
                step = p.get("step")
                detail = p.get("detail", "")
                tool_name = p.get("tool_name")
                print(f"--> [AGENT PROGRESS] [{step}] {tool_name or ''}: {detail}")

            elif msg_type == MessageType.FINAL_RESPONSE:
                p = data.get("payload", {})
                print("\n================ FINAL RESPONSE ================")
                print(p.get("content"))
                if p.get("published_urls"):
                    print("\nPublished URLs:")
                    for url in p.get("published_urls", []):
                        print(f" - {url}")
                print("================================================")
                break


if __name__ == "__main__":
    test_prompt = sys.argv[1] if len(sys.argv) > 1 else "Suggest the best PC build under 300 OMR with prices, links, parts used, images, and cheapest solutions."
    url = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_WS_URL
    asyncio.run(run_test(test_prompt, url))
