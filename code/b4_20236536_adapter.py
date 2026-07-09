from pathlib import Path
import importlib.util

B4_PATH = Path("/root/sd_20236536/b4_work")
B4_FILE = B4_PATH / "b4_local_agent_llm_clean.py"
B4_MODEL_CONFIG = B4_PATH / "configs" / "model.yaml"

def _load_clean_b4():
    if not B4_FILE.exists():
        raise FileNotFoundError(f"B4 clean file not found: {B4_FILE}")
    spec = importlib.util.spec_from_file_location("b4_local_agent_llm_clean_20236536", B4_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

_clean_b4 = _load_clean_b4()

def generate_ai_message(
    model_config=None,
    messages=None,
    tools_schema=None,
    mode="prompt_json",
    artifact_dir=None,
    artifact_stem=None,
):
    return _clean_b4.generate_ai_message(
        model_config=str(B4_MODEL_CONFIG),
        messages=messages or [],
        tools_schema=tools_schema or [],
        mode=mode,
        artifact_dir=artifact_dir,
        artifact_stem=artifact_stem,
    )
