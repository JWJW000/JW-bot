"""长期记忆管理：读取/更新 memory.json，控制记忆规模与更新时机"""
import json
import os
from datetime import datetime
from typing import Any

# 记忆抽取用的简单规则关键词（可后续改为调用模型）
MEMORY_KEYWORDS = ["我是", "我习惯", "我希望", "我不想", "我偏好", "我是做", "我搞"]


def get_memory_path(user_id: str, memory_dir: str) -> str:
    return os.path.join(memory_dir, "memory.json")


def load_memory(user_id: str = "default", memory_dir: str | None = None) -> dict[str, Any]:
    from config import MEMORY_DIR
    path = get_memory_path(user_id, memory_dir or MEMORY_DIR)
    if not os.path.exists(path):
        return {
            "user_id": user_id,
            "profile": {"background": "", "preferences": [], "constraints": []},
            "updated_at": datetime.now().strftime("%Y-%m-%d"),
        }
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(data: dict[str, Any], memory_dir: str | None = None) -> None:
    from config import MEMORY_DIR
    dir_path = memory_dir or MEMORY_DIR
    os.makedirs(dir_path, exist_ok=True)
    path = os.path.join(dir_path, "memory.json")
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def should_update_memory(text: str) -> bool:
    """是否可能包含可长期记忆的信息。"""
    return any(k in text for k in MEMORY_KEYWORDS)


def extract_memory_simple(user_message: str) -> dict[str, Any] | None:
    """简单抽取：仅作占位，实际可接入 LLM 做抽取。返回可合并到 profile 的增量。"""
    if not user_message or not should_update_memory(user_message):
        return None
    # 占位：把整句当作一条偏好（生产环境应调用模型抽取）
    return {"preferences": [user_message.strip()[:200]]}


def update_memory(memory: dict[str, Any], new_data: dict[str, Any] | None) -> dict[str, Any]:
    """将抽取结果合并进 memory.profile，控制规模。"""
    if not new_data:
        return memory
    profile = memory.setdefault("profile", {})
    for key, value in new_data.items():
        if key == "background" and value:
            profile["background"] = value[:300]
        elif key == "preferences" and value:
            existing = profile.get("preferences", [])
            for v in value[:5]:  # 最多新增 5 条
                if v and v not in existing:
                    existing.append(v)
            profile["preferences"] = existing[-10:]  # 最多保留 10 条
        elif key == "constraints" and value:
            existing = profile.get("constraints", [])
            for v in value[:5]:
                if v and v not in existing:
                    existing.append(v)
            profile["constraints"] = existing[-5:]
    memory["profile"] = profile
    return memory
