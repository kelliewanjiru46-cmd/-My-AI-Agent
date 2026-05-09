import json
from datetime import datetime

# ── TOOL FUNCTIONS ──────────────────────────────────────

def calculate(expression: str) -> str:
    """Safely evaluate a math expression like '12 * 7 + 3'"""
    try:
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception as e:
        return f"Error: {e}"

def get_current_time() -> str:
    """Return the current date and time"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def remember(key: str, value: str) -> str:
    """Store a fact in memory"""
    _memory[key] = value
    return f"Remembered: {key} = {value}"

def recall(key: str) -> str:
    """Retrieve a fact from memory"""
    return _memory.get(key, "Not found in memory.")

# In-memory storage dictionary
_memory = {}

# ── TOOL REGISTRY ────────────────────────────────────────
# This is the map your agent uses to find and run tools

TOOLS = {
    "calculate": calculate,
    "get_current_time": get_current_time,
    "remember": remember,
    "recall": recall,
}

# ── TOOL DESCRIPTIONS FOR THE LLM ───────────────────────
# This JSON tells the AI what tools exist and how to use them

TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "calculate",
        "description": "Evaluates a math expression and returns the result",
        "parameters": {"type": "object", "properties": {
            "expression": {"type": "string", "description": "e.g. '15 * 24 / 2'"}},
            "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "get_current_time",
        "description": "Returns the current date and time",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "remember",
        "description": "Save a key-value fact into memory",
        "parameters": {"type": "object", "properties": {
            "key": {"type": "string"},
            "value": {"type": "string"}},
            "required": ["key", "value"]}}},
    {"type": "function", "function": {
        "name": "recall",
        "description": "Retrieve a saved fact from memory by key",
        "parameters": {"type": "object", "properties": {
            "key": {"type": "string"}},
            "required": ["key"]}}},
]