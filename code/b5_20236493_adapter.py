from pathlib import Path
import importlib.util
import json

B5_PATH = Path("/root/siton-tmp/02_agent/20236493/code/b5_memory.py")
PROJECT_ROOT = Path("/root/siton-tmp/02_agent/20236493")
B5_CONFIG = PROJECT_ROOT / "configs" / "memory.yaml"

def _load_external_b5():
    if not B5_PATH.exists():
        raise FileNotFoundError(f"external B5 file not found: {B5_PATH}")
    spec = importlib.util.spec_from_file_location("b5_memory_20236493", B5_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def _write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

_external_b5 = _load_external_b5()

def load_memory(memory_config=None, selected_memory_ids=None, use_global_memory=True, query="", outdir=None):
    result = _external_b5.load_memory(
        config={"config": str(B5_CONFIG)},
        project_root=str(PROJECT_ROOT),
        query=query,
        memory_ids=selected_memory_ids or None,
        include_global=use_global_memory,
        limit=3,
    )

    docs = result.get("selected_memory_docs")
    if docs is None:
        docs = result.get("selected", [])

    normalized = {
        "status": result.get("status", "success"),
        "query": result.get("query", query),
        "selected_memory_docs": [
            {
                "memory_id": item.get("memory_id", item.get("id", "")),
                "memory_type": item.get("memory_type", item.get("type", "unknown")),
                "title": item.get("title", ""),
                "path": item.get("path", ""),
                "content": item.get("content", ""),
                "truncated": item.get("truncated", False),
            }
            for item in docs
        ],
        "raw_result": result,
        "errors": result.get("errors", []),
    }

    if outdir:
        _write_json(Path(outdir) / "selected_memory.json", normalized)

    return normalized

def save_memory(memory_config=None, conversation_id="", save_type="conversation", messages_path=None, trace_path=None, answer_path=None, outdir=None):
    messages = json.load(open(messages_path, encoding="utf-8")) if messages_path else []
    trace = json.load(open(trace_path, encoding="utf-8")) if trace_path else {}
    final_answer = Path(answer_path).read_text(encoding="utf-8") if answer_path else ""

    user_input = trace.get("user_input", "")
    if not user_input:
        turns = trace.get("turns") or []
        if turns:
            user_input = turns[0].get("user_input", "")

    payload = {
        "type": save_type,
        "title": f"Agent run memory {conversation_id}",
        "summary": "本次 Agent 运行记录",
        "conversation_id": conversation_id,
        "user_input": user_input,
        "messages": messages,
        "trace": trace,
        "final_answer": final_answer,
    }

    result = _external_b5.save_memory(
        payload=payload,
        config={"config": str(B5_CONFIG)},
        project_root=str(PROJECT_ROOT),
    )

    normalized = {
        "status": result.get("status", "success"),
        "conversation_id": conversation_id,
        "memory_type": save_type,
        "raw_result": result,
    }

    if outdir:
        _write_json(Path(outdir) / "saved_memory.json", normalized)

    return normalized
