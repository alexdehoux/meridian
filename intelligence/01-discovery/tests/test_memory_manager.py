# tests/test_memory_manager.py
import json
import tempfile
from pathlib import Path
from state.memory_manager import MemoryManager

SAMPLE_BRIEF = {
    "session_id": "test-001",
    "generated_at": "2026-05-07T10:00:00Z",
    "confidence_level": "high",
    "pain_themes": [{"theme": "DNS setup is too complex", "frequency": "high", "evidence": ["domain verification failed."], "confidence_score": 0.9, "signal_class_present": "behavioral"}],
    "contradictions": [],
    "roadmap_gaps": [],
    "fast_follows": [],
    "low_hanging_fruit": [],
    "items_to_reconsider": [],
    "grounding_check_passed": True,
    "human_review_required": False
}

def test_append_discovery_cycle():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({"memory_version": "1.0", "created_at": "2026-05-07T00:00:00Z", "updated_at": "2026-05-07T00:00:00Z", "discovery_cycles": [], "persistent_contradictions": [], "unresolved_roadmap_gaps": [], "prior_decisions": [], "hallucination_log": []}, f)
        tmppath = Path(f.name)

    manager = MemoryManager(tmppath)
    manager.append_cycle(SAMPLE_BRIEF, brief_path="outputs/brief_001.json", human_reviewed=False)

    state = json.loads(tmppath.read_text())
    assert len(state["discovery_cycles"]) == 1
    cycle = state["discovery_cycles"][0]
    assert cycle["session_id"] == "test-001"
    assert cycle["confidence_level"] == "high"
    assert "DNS setup is too complex" in cycle["key_findings"]

def test_query_prior_context_returns_empty_by_default():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({"memory_version": "1.0", "created_at": "2026-05-07T00:00:00Z", "updated_at": "2026-05-07T00:00:00Z", "discovery_cycles": [], "persistent_contradictions": [], "unresolved_roadmap_gaps": [], "prior_decisions": [], "hallucination_log": []}, f)
        tmppath = Path(f.name)

    manager = MemoryManager(tmppath)
    ctx = manager.query_prior_context()
    assert ctx["persistent_contradictions"] == []
    assert ctx["unresolved_roadmap_gaps"] == []
    assert ctx["prior_decisions"] == []

def test_query_prior_context_returns_populated_fields():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({
            "memory_version": "1.0",
            "created_at": "2026-05-07T00:00:00Z",
            "updated_at": "2026-05-07T00:00:00Z",
            "discovery_cycles": [],
            "persistent_contradictions": [{"description": "Recurring automation shows silent failures"}],
            "unresolved_roadmap_gaps": [{"description": "Partial payment support missing"}],
            "prior_decisions": [{"description": "Deprioritized mobile until Q3"}],
            "hallucination_log": []
        }, f)
        tmppath = Path(f.name)

    manager = MemoryManager(tmppath)
    ctx = manager.query_prior_context()
    assert len(ctx["persistent_contradictions"]) == 1
    assert ctx["persistent_contradictions"][0]["description"] == "Recurring automation shows silent failures"
    assert len(ctx["unresolved_roadmap_gaps"]) == 1
    assert len(ctx["prior_decisions"]) == 1

def test_append_does_not_overwrite_existing_cycles():
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        json.dump({"memory_version": "1.0", "created_at": "2026-05-07T00:00:00Z", "updated_at": "2026-05-07T00:00:00Z", "discovery_cycles": [{"session_id": "existing"}], "persistent_contradictions": [], "unresolved_roadmap_gaps": [], "prior_decisions": [], "hallucination_log": []}, f)
        tmppath = Path(f.name)

    manager = MemoryManager(tmppath)
    manager.append_cycle(SAMPLE_BRIEF, brief_path="outputs/brief_002.json", human_reviewed=False)

    state = json.loads(tmppath.read_text())
    assert len(state["discovery_cycles"]) == 2
    assert state["discovery_cycles"][0]["session_id"] == "existing"
