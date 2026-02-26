import json
import time
from typing import Dict, Any
import requests


class ComfyUIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def queue_prompt(self, workflow: Dict[str, Any]) -> str:
        resp = requests.post(f"{self.base_url}/prompt", json={"prompt": workflow}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data["prompt_id"]

    def wait_for_completion(self, prompt_id: str, poll_interval: float = 1.0, timeout: float = 600.0) -> Dict[str, Any]:
        start = time.time()
        while True:
            if time.time() - start > timeout:
                raise TimeoutError("ComfyUI job timed out.")
            resp = requests.get(f"{self.base_url}/history/{prompt_id}", timeout=30)
            resp.raise_for_status()
            data = resp.json()
            if prompt_id in data:
                return data[prompt_id]
            time.sleep(poll_interval)
