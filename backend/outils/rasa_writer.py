import yaml
from pathlib import Path
import subprocess
import shutil
import sys
from typing import Iterable

RASA_BASE = Path("rasa")  # adjust if your rasa project root is different
NLU_FILE = RASA_BASE / "data" / "nlu.yml"
RULES_FILE = RASA_BASE / "data" / "rules.yml"
DOMAIN_FILE = RASA_BASE / "domain.yml"

# --- YAML helpers ---

class LiteralStr(str):
    """Marker type to force PyYAML to emit a block scalar (|)."""

def _literal_str_representer(dumper, data):
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')

yaml.add_representer(LiteralStr, _literal_str_representer)

def atomic_write(path: Path, text: str):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)

def load_yaml(file_path: Path):
    if not file_path.exists():
        return {}
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def dump_yaml(data) -> str:
    # Single point to dump with our representers and options
    return yaml.dump(data, sort_keys=False, allow_unicode=True)

def save_yaml(file_path: Path, data):
    atomic_write(file_path, dump_yaml(data))

def ensure_version(data: dict, default_version: str = "3.1"):
    # Only set if not present; don't overwrite user’s version
    if isinstance(data, dict) and "version" not in data:
        data["version"] = str(default_version)

# --- Normalization utilities ---

def _normalize_example_lines(examples: Iterable[str]) -> list[str]:
    normed = []
    for line in examples:
        if not line:
            continue
        # strip bullet and whitespace: "-  hello" -> "hello"
        s = line.strip()
        if s.startswith("-"):
            s = s[1:].strip()
        if s and not s.startswith("#"):  # ignore comments
            normed.append(s)
    # Order-preserving dedupe
    seen = set()
    out = []
    for s in normed:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out

def _examples_to_block(examples: list[str]) -> LiteralStr:
    # Rasa wants the dashed list within a block scalar
    content = "\n".join(f"- {ex}" for ex in examples)
    return LiteralStr(content if content.endswith("\n") else content)

# --- NLU ---

def add_intent_to_nlu(intent_name: str, examples: list[str]):
    data = load_yaml(NLU_FILE)

    if not isinstance(data, dict):
        data = {}
    ensure_version(data)
    if "nlu" not in data or not isinstance(data["nlu"], list):
        data["nlu"] = []

    # Try to find existing block
    for intent in data["nlu"]:
        if isinstance(intent, dict) and intent.get("intent") == intent_name:
            # Existing examples may be str (block scalar) or None
            existing_block = intent.get("examples") or ""
            existing_lines = existing_block.split("\n")
            merged = _normalize_example_lines(existing_lines + list(examples))
            intent["examples"] = _examples_to_block(merged)
            save_yaml(NLU_FILE, data)
            return

    # Create new block
    merged = _normalize_example_lines(examples)
    block = {"intent": intent_name, "examples": _examples_to_block(merged)}
    data["nlu"].append(block)
    save_yaml(NLU_FILE, data)

# --- Rules ---

def add_intent_to_rules(intent_name: str):
    data = load_yaml(RULES_FILE)

    if not isinstance(data, dict):
        data = {}
    ensure_version(data)
    if "rules" not in data or not isinstance(data["rules"], list):
        data["rules"] = []

    existing_rules = {
        rule.get("rule") for rule in data["rules"]
        if isinstance(rule, dict)
    }

    rule_name = f"run {intent_name}"
    if rule_name in existing_rules:
        return

    block = {
        "rule": rule_name,
        "steps": [
            {"intent": intent_name},
            {"action": "action_call_dynamic_endpoint"}
        ]
    }
    data["rules"].append(block)
    save_yaml(RULES_FILE, data)

# --- Domain ---

def add_intent_to_domain(intent_name: str):
    data = load_yaml(DOMAIN_FILE)

    if not isinstance(data, dict):
        data = {}
    ensure_version(data)
    if "intents" not in data or not isinstance(data["intents"], list):
        data["intents"] = []
    if "actions" not in data or not isinstance(data["actions"], list):
        data["actions"] = []

    if intent_name not in data["intents"]:
        data["intents"].append(intent_name)

    if "action_call_dynamic_endpoint" not in data["actions"]:
        data["actions"].append("action_call_dynamic_endpoint")

    save_yaml(DOMAIN_FILE, data)

# --- Training ---

def retrain_rasa():
    cmds = [
        (["rasa", "train"], None),
        ([sys.executable, "-m", "rasa", "train"], None),  # fallback
    ]
    for cmd, env in cmds:
        try:
            result = subprocess.run(
                cmd,
                cwd=RASA_BASE,
                capture_output=True,
                text=True,
                check=True,
                env=env
            )
            print("✅ Rasa retrained successfully")
            print(result.stdout)
            return
        except FileNotFoundError:
            continue
        except subprocess.CalledProcessError as e:
            # If rasa found but training failed, surface logs and stop
            print("❌ Rasa retraining failed")
            print(e.stdout)
            print(e.stderr)
            return
    print("❌ Could not find the Rasa CLI. Make sure Rasa is installed and on PATH, or install it in the current Python environment.")
