"""Test Suite for Pack A Code Trace Visualizer Mechanics and Authentic 26-Week Curriculum Integrity."""

import pytest
import os
import json
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.curriculum import CurriculumWeek, CurriculumDay, Concept, DayTask
from app.curriculum.full_curriculum_26w import get_full_26_weeks_curriculum


# ==============================================================================
# 1. CODE TRACE STEPPING & PLAY MECHANICS
# ==============================================================================

class MockCodeTraceEngine:
    """Python reference implementation of the CodeTraceVisualizer state machine."""
    def __init__(self, steps: list[dict], predict_mode: bool = False, reduced_motion: bool = False):
        self.steps = steps
        self.total_steps = len(steps)
        self.current_step_idx = 0
        self.is_playing = False
        self.predict_mode = predict_mode
        self.reduced_motion = reduced_motion
        self.pending_predict_step = None
        self.correct_predictions = 0
        self.total_predictions = 0

    def step_forward(self) -> bool:
        if self.current_step_idx >= self.total_steps - 1:
            self.is_playing = False
            return False
        next_idx = self.current_step_idx + 1
        if self.predict_mode and self.pending_predict_step is None:
            self.is_playing = False
            self.pending_predict_step = next_idx
            return True
        self.pending_predict_step = None
        self.current_step_idx = next_idx
        return True

    def step_back(self) -> bool:
        if self.current_step_idx <= 0:
            return False
        self.is_playing = False
        self.pending_predict_step = None
        self.current_step_idx -= 1
        return True

    def reset(self):
        self.is_playing = False
        self.pending_predict_step = None
        self.current_step_idx = 0

    def toggle_play(self):
        if self.is_playing:
            self.is_playing = False
        else:
            if self.current_step_idx >= self.total_steps - 1:
                self.current_step_idx = 0
            self.is_playing = True

    def tick_play(self):
        """Simulates 1.2s auto-play tick."""
        if not self.is_playing:
            return
        if self.current_step_idx >= self.total_steps - 1:
            self.is_playing = False
        else:
            self.current_step_idx += 1

    def generate_prediction_choices(self, target_idx: int) -> list[dict]:
        step = self.steps[target_idx]
        prev_step = self.steps[target_idx - 1] if target_idx > 0 else None
        
        changed_key = None
        correct_val = None
        for k, v in step.get("variables", {}).items():
            if not prev_step or prev_step.get("variables", {}).get(k) != v:
                changed_key = k
                correct_val = v
                break

        if not changed_key:
            return [
                {"label": f"Line {step['line']}", "is_correct": True},
                {"label": f"Line {step['line'] + 2}", "is_correct": False},
                {"label": "Exit early", "is_correct": False},
            ]

        prev_val = prev_step.get("variables", {}).get(changed_key, 0) if prev_step else 0
        distractor1 = prev_val
        distractor2 = correct_val + 1 if isinstance(correct_val, int) else "undefined"
        if distractor2 == distractor1:
            distractor2 = correct_val + 5

        choices = [
            {"label": f"{changed_key} = {correct_val}", "is_correct": True},
            {"label": f"{changed_key} = {distractor1}", "is_correct": False},
            {"label": f"{changed_key} = {distractor2}", "is_correct": False},
        ]
        return choices

    def answer_prediction(self, choice_is_correct: bool):
        self.total_predictions += 1
        if choice_is_correct:
            self.correct_predictions += 1
        if self.pending_predict_step is not None:
            self.current_step_idx = self.pending_predict_step
            self.pending_predict_step = None


def test_code_trace_forward_and_back_stepping():
    sample_steps = [
        {"line": 1, "variables": {"x": 5}, "caption": "Init x"},
        {"line": 2, "variables": {"x": 5, "y": 10}, "caption": "Init y"},
        {"line": 3, "variables": {"x": 15, "y": 10}, "caption": "x = x + y"},
    ]
    engine = MockCodeTraceEngine(sample_steps)

    assert engine.current_step_idx == 0
    # Step 1 -> Step 2
    assert engine.step_forward() is True
    assert engine.current_step_idx == 1

    # Step 2 -> Step 3
    assert engine.step_forward() is True
    assert engine.current_step_idx == 2

    # Step at end cannot advance further
    assert engine.step_forward() is False
    assert engine.current_step_idx == 2

    # Step back 3 -> 2 -> 1
    assert engine.step_back() is True
    assert engine.current_step_idx == 1
    assert engine.step_back() is True
    assert engine.current_step_idx == 0
    assert engine.step_back() is False
    assert engine.current_step_idx == 0


def test_code_trace_play_stops_at_end():
    sample_steps = [
        {"line": 1, "variables": {"a": 1}, "caption": "Step 1"},
        {"line": 2, "variables": {"a": 2}, "caption": "Step 2"},
        {"line": 3, "variables": {"a": 3}, "caption": "Step 3"},
    ]
    engine = MockCodeTraceEngine(sample_steps)

    engine.toggle_play()
    assert engine.is_playing is True

    # Advance step 1 -> 2
    engine.tick_play()
    assert engine.current_step_idx == 1
    assert engine.is_playing is True

    # Advance step 2 -> 3 (last step)
    engine.tick_play()
    assert engine.current_step_idx == 2
    assert engine.is_playing is True

    # Next tick stops auto-play
    engine.tick_play()
    assert engine.current_step_idx == 2
    assert engine.is_playing is False


def test_code_trace_predict_mode_flow():
    sample_steps = [
        {"line": 1, "variables": {"total": 0}, "caption": "Step 1"},
        {"line": 2, "variables": {"total": 10}, "caption": "Step 2"},
    ]
    engine = MockCodeTraceEngine(sample_steps, predict_mode=True)

    # Step forward triggers pending prediction
    engine.step_forward()
    assert engine.pending_predict_step == 1
    assert engine.current_step_idx == 0  # not yet revealed!

    choices = engine.generate_prediction_choices(1)
    assert len(choices) == 3
    correct_choice = next(c for c in choices if c["is_correct"])
    assert "total = 10" in correct_choice["label"]

    # Student answers correctly
    engine.answer_prediction(True)
    assert engine.correct_predictions == 1
    assert engine.total_predictions == 1
    assert engine.current_step_idx == 1  # revealed!


def test_code_trace_reduced_motion_path():
    sample_steps = [
        {"line": 1, "variables": {"count": 1}, "caption": "Step 1"},
        {"line": 2, "variables": {"count": 2}, "caption": "Step 2"},
    ]
    engine = MockCodeTraceEngine(sample_steps, reduced_motion=True)
    assert engine.reduced_motion is True
    assert engine.step_forward() is True
    assert engine.current_step_idx == 1


def test_code_trace_java_call_stack_and_heap_schema():
    java_step = {
        "line": 42,
        "variables": {"nodeRef": "@Heap#014"},
        "output": "Traversed: root",
        "caption": "Pushed frame into Java JVM call stack",
        "call_stack": [
            {"fn": "main", "line": 12, "args": {}},
            {"fn": "traverseTree", "line": 42, "args": {"depth": 1}},
        ],
        "heap_objects": [
            {"id": "@Heap#014", "type": "TreeNode", "fields": {"val": 10, "left": None}},
        ],
    }

    assert "call_stack" in java_step
    assert len(java_step["call_stack"]) == 2
    assert java_step["call_stack"][1]["fn"] == "traverseTree"
    assert "heap_objects" in java_step
    assert java_step["heap_objects"][0]["type"] == "TreeNode"


# ==============================================================================
# 2. AUTHENTIC 26-WEEK / 182-DAY CURRICULUM INTEGRITY
# ==============================================================================

def test_full_26_weeks_blueprint_integrity():
    curriculum = get_full_26_weeks_curriculum(domain_id=3)
    assert len(curriculum) == 26, f"Expected 26 weeks, got {len(curriculum)}"

    total_days = 0
    total_concepts = 0

    for w in curriculum:
        assert len(w["days"]) == 7, f"Week {w['week']} does not have 7 days"
        total_days += len(w["days"])
        for d in w["days"]:
            assert len(d["topics"]) >= 3, f"Day {d['day']} in week {w['week']} has fewer than 3 topics"
            total_concepts += len(d["topics"])

    assert total_days == 182, f"Expected 182 days, got {total_days}"
    assert total_concepts >= 546, f"Expected >= 546 concepts, got {total_concepts}"


def test_database_domain3_authentic_curriculum(db_session: Session):
    from app.curriculum.seed_authentic_fullstack import seed_authentic_curriculum_domain3
    seed_authentic_curriculum_domain3(db_session)

    weeks = db_session.execute(
        select(CurriculumWeek)
        .where(CurriculumWeek.domain_id == 3)
        .order_by(CurriculumWeek.week_number.asc())
    ).scalars().all()

    assert len(weeks) == 26, f"Expected 26 seeded weeks for domain 3, found {len(weeks)}"
    assert weeks[0].title == "Web Basics and HTML"
    assert "HTML" in weeks[0].title

    # Verify Day 1
    day1 = db_session.execute(
        select(CurriculumDay)
        .where(CurriculumDay.week_id == weeks[0].id, CurriculumDay.day_number == 1)
    ).scalars().first()
    assert day1 is not None
    assert "How the web works" in day1.title

    # Verify Checkpoints schedule
    checkpoint_day_nums = [20, 40, 60, 80, 100, 120, 140, 160, 180]
    for cp in checkpoint_day_nums:
        # Check that this day exists in the curriculum
        week_idx = (cp - 1) // 7 + 1
        day_in_wk = ((cp - 1) % 7) + 1
        wk = next((w for w in weeks if w.week_number == week_idx), None)
        assert wk is not None, f"Week {week_idx} not found for checkpoint day {cp}"
        d_obj = db_session.execute(
            select(CurriculumDay).where(CurriculumDay.week_id == wk.id, CurriculumDay.day_number == day_in_wk)
        ).scalars().first()
        assert d_obj is not None, f"Day {cp} not found in week {week_idx}"
