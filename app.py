"""
Mixed Jarvis - Universal Render & Cloud Entrypoint
Allows running directly with:
  uvicorn app:app --host 0.0.0.0 --port $PORT
or:
  python app.py
"""
import os
import sys

_cur_dir = os.path.dirname(os.path.abspath(__file__))
if _cur_dir not in sys.path:
    sys.path.insert(0, _cur_dir)

from cloud_render.main import app
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
