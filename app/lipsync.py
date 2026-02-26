import json
import os
from typing import Optional
from .comfy_client import ComfyUIClient
from .ffmpeg_utils import run_cmd


def apply_lipsync(
    input_video: str,
    output_video: str,
    mode: str,
    comfy_url: str,
    workflow_path: str,
    lipsync_cmd: str = "",
) -> str:
    if mode == "none":
        return input_video

    if mode == "external":
        if not lipsync_cmd:
            raise ValueError("LIPSYNC_CMD is not set.")
        cmd = lipsync_cmd.format(input=input_video, output=output_video).split(" ")
        run_cmd(cmd)
        return output_video

    if mode == "comfy":
        if not os.path.exists(workflow_path):
            raise FileNotFoundError(f"Workflow not found: {workflow_path}")
        with open(workflow_path, "r", encoding="utf-8") as f:
            workflow = json.load(f)

        workflow = _inject_paths(workflow, input_video, output_video)
        client = ComfyUIClient(comfy_url)
        prompt_id = client.queue_prompt(workflow)
        client.wait_for_completion(prompt_id)
        return output_video

    raise ValueError(f"Unknown lipsync mode: {mode}")


def _inject_paths(workflow, input_video: str, output_video: str):
    for _, node in workflow.items():
        if not isinstance(node, dict):
            continue
        inputs = node.get("inputs", {})
        if "video" in inputs:
            inputs["video"] = input_video
        if "output" in inputs:
            inputs["output"] = output_video
    return workflow
