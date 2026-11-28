"""
Mixed Jarvis - WhatsApp Web Bridge Manager (Python <-> Node.js Baileys)
Ensures Node.js is present, installs Baileys dependencies, launches the WhatsApp Web
multi-device daemon on Render.com, and handles pairing & communication.

Hardcoded Master Admin: Khxzi (+968 95956361)
Bot Phone: +968 77956361
"""

import os
import sys
import shutil
import tarfile
import asyncio
import logging
import urllib.request
import httpx
from typing import Dict, Any, Optional

logger = logging.getLogger("JarvisWhatsAppBridge")

NODE_VERSION = "v20.18.0"
ARCH = "x64" # Render linux architecture
NODE_URL = f"https://nodejs.org/dist/{NODE_VERSION}/node-{NODE_VERSION}-linux-{ARCH}.tar.xz"

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
WHATSAPP_DIR = os.path.join(CUR_DIR, "whatsapp")
LOCAL_NODE_DIR = os.path.join(CUR_DIR, ".node")
INTERNAL_PORT = int(os.getenv("WHATSAPP_INTERNAL_PORT", "3001"))
BRIDGE_BASE_URL = f"http://127.0.0.1:{INTERNAL_PORT}"

# Hardcoded Master Admin
KHXZI_PHONE = "96895956361"
BOT_PHONE = "96877956361"


class WhatsAppBridgeManager:
    def __init__(self):
        self.process: Optional[asyncio.subprocess.Process] = None
        self._running = False
        self._keepalive_task: Optional[asyncio.Task] = None

    def ensure_node_available(self):
        """Verifies node and npm exist in PATH, or downloads portable Node on Render."""
        # 1. Check existing PATH
        if shutil.which("node") and shutil.which("npm"):
            logger.info(f"Node.js found in system PATH: {shutil.which('node')}")
            return True

        # 2. Check local portable .node directory
        local_node_bin = os.path.join(LOCAL_NODE_DIR, "bin")
        if os.path.exists(os.path.join(local_node_bin, "node")):
            logger.info(f"Found local portable Node.js at {local_node_bin}")
            os.environ["PATH"] = f"{local_node_bin}:{os.environ.get('PATH', '')}"
            return True

        # 3. Download portable Node.js on Linux (Render runtime)
        if sys.platform.startswith("linux"):
            try:
                logger.info(f"Downloading portable Node.js {NODE_VERSION} from {NODE_URL}...")
                os.makedirs(LOCAL_NODE_DIR, exist_ok=True)
                tar_path = os.path.join(CUR_DIR, "node_temp.tar.xz")
                urllib.request.urlretrieve(NODE_URL, tar_path)
                logger.info("Extracting Node.js tarball...")
                with tarfile.open(tar_path, "r:xz") as tar:
                    # Strip first component (e.g. node-v20.18.0-linux-x64)
                    for member in tar.getmembers():
                        parts = member.name.split("/", 1)
                        if len(parts) > 1:
                            member.name = parts[1]
                            tar.extract(member, LOCAL_NODE_DIR)
                if os.path.exists(tar_path):
                    os.remove(tar_path)
                os.environ["PATH"] = f"{local_node_bin}:{os.environ.get('PATH', '')}"
                logger.info("Portable Node.js successfully installed and added to PATH.")
                return True
            except Exception as e:
                logger.error(f"Failed to download/extract portable Node.js: {e}")
                return False

        logger.warning("Node.js not found in PATH and platform is not Linux.")
        return False

    async def ensure_dependencies_installed(self):
        """Runs npm install if node_modules does not exist."""
        node_modules = os.path.join(WHATSAPP_DIR, "node_modules")
        if os.path.exists(node_modules):
            return True

        logger.info(f"Installing WhatsApp Baileys dependencies in {WHATSAPP_DIR}...")
        try:
            proc = await asyncio.create_subprocess_exec(
                "npm", "install", "--omit=dev",
                cwd=WHATSAPP_DIR,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()
            if proc.returncode == 0:
                logger.info("npm install completed successfully.")
                return True
            else:
                logger.error(f"npm install failed: {stderr.decode()}")
                return False
        except Exception as e:
            logger.error(f"Error running npm install: {e}")
            return False

    async def start(self):
        """Starts the WhatsApp Node.js background process."""
        self._running = True
        self.ensure_node_available()
        await self.ensure_dependencies_installed()

        index_js = os.path.join(WHATSAPP_DIR, "index.js")
        if not os.path.exists(index_js):
            logger.error(f"WhatsApp bridge index.js not found at {index_js}")
            return

        async def _supervise():
            while self._running:
                try:
                    logger.info("Starting WhatsApp Baileys engine (node index.js)...")
                    env = os.environ.copy()
                    env["WHATSAPP_INTERNAL_PORT"] = str(INTERNAL_PORT)
                    env["WHATSAPP_BOT_PHONE"] = BOT_PHONE
                    self.process = await asyncio.create_subprocess_exec(
                        "node", "index.js",
                        cwd=WHATSAPP_DIR,
                        env=env,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE
                    )

                    async def log_stream(stream, prefix):
                        while True:
                            line = await stream.readline()
                            if not line:
                                break
                            logger.info(f"{prefix} {line.decode().rstrip()}")

                    asyncio.create_task(log_stream(self.process.stdout, "[Baileys]"))
                    asyncio.create_task(log_stream(self.process.stderr, "[Baileys ERR]"))

                    await self.process.wait()
                    logger.warning(f"WhatsApp Baileys process exited with code {self.process.returncode}")
                except Exception as e:
                    logger.error(f"Error in WhatsApp supervisor loop: {e}")

                if self._running:
                    await asyncio.sleep(5)

        self._keepalive_task = asyncio.create_task(_supervise())

    async def stop(self):
        """Stops the WhatsApp bridge."""
        self._running = False
        if self._keepalive_task:
            self._keepalive_task.cancel()
        if self.process:
            try:
                self.process.terminate()
                await self.process.wait()
            except Exception:
                pass

    async def get_status(self) -> Dict[str, Any]:
        """Queries the local Node.js Baileys status endpoint."""
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(f"{BRIDGE_BASE_URL}/status")
                if res.status_code == 200:
                    return res.json()
        except Exception:
            pass

        return {
            "status": "starting",
            "connected": False,
            "bot_phone": f"+{BOT_PHONE}",
            "master_admin": f"Khxzi (+{KHXZI_PHONE})",
            "active_pairing_code": None,
            "expires_in_seconds": 0,
            "has_saved_session": os.path.exists(os.path.join(WHATSAPP_DIR, "auth_info_baileys", "creds.json"))
        }

    async def request_pairing_code(self, phone_number: str = BOT_PHONE) -> Dict[str, Any]:
        """Requests official 8-character pairing code from WhatsApp servers."""
        clean_phone = phone_number.replace("+", "").replace(" ", "")
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(
                    f"{BRIDGE_BASE_URL}/pair",
                    json={"phone_number": clean_phone}
                )
                if res.status_code == 200:
                    return res.json()
                else:
                    return {
                        "success": False,
                        "error": res.json().get("error", "Failed to obtain pairing code")
                    }
        except Exception as e:
            return {
                "success": False,
                "error": f"WhatsApp bridge communication failed: {str(e)}"
            }

    async def get_permissions(self) -> Dict[str, Any]:
        """Returns Master Admin and allowed friend contacts."""
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(f"{BRIDGE_BASE_URL}/permissions")
                if res.status_code == 200:
                    return res.json()
        except Exception:
            pass

        return {
            "master_admin": {"phone": KHXZI_PHONE, "name": "Khxzi", "role": "MASTER_ADMIN"},
            "allowed_contacts": {}
        }

    async def add_permission(self, phone_number: str, contact_name: str, role: str = "FRIEND_CHILL") -> Dict[str, Any]:
        """Adds or updates an allowed friend contact."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.post(
                    f"{BRIDGE_BASE_URL}/permissions",
                    json={"phone_number": phone_number, "contact_name": contact_name, "role": role}
                )
                if res.status_code == 200:
                    return res.json()
        except Exception as e:
            return {"success": False, "error": str(e)}

        return {"success": False, "error": "Could not connect to WhatsApp bridge"}


# Singleton instance
whatsapp_bridge = WhatsAppBridgeManager()
