"""Unit tests for validation and profile building."""

from __future__ import annotations

from validation import build_profile, validate_inputs


def test_validate_inputs_all_valid():
    errors = validate_inputs(
        name="Niketha",
        age=30,
        weight=140,
        equipment_access=["Home dumbbells"],
        injuries="None",
    )
    assert errors == []


def test_validate_inputs_accepts_free_text_injuries():
    errors = validate_inputs(
        name="Niketha",
        age=30,
        weight=140,
        equipment_access=["Full gym"],
        injuries="no overhead pressing, mild lower back tightness",
    )
    assert errors == []


def test_validate_inputs_empty_name():
    errors = validate_inputs("", 30, 140, ["Full gym"], "None")
    assert "Please enter a valid name." in errors


def test_validate_inputs_name_must_start_with_letter():
    errors = validate_inputs("9Niketha", 30, 140, ["Full gym"], "None")
    assert any("alphabet letter" in e for e in errors)


def test_validate_inputs_age_and_weight_bounds():
    errors = validate_inputs("Alex", 0, 600, ["Full gym"], "None")
    assert "Please enter a realistic age between 1 and 120." in errors
    assert "Weight must be between 1 and 500 pounds." in errors


def test_validate_inputs_equipment_required():
    errors = validate_inputs("Alex", 25, 150, [], "None")
    assert "Equipment access is required." in errors


def test_validate_inputs_equipment_mutex():
    errors = validate_inputs(
        "Alex",
        25,
        150,
        ["No equipment", "Full gym"],
        "None",
    )
    assert "Choose either No equipment or Full gym, not both." in errors


def test_validate_inputs_injuries_required():
    errors = validate_inputs("Alex", 25, 150, ["Full gym"], "   ")
    assert any("injuries or limitations" in e for e in errors)


def test_build_profile_casts_ints_and_strips_injuries():
    profile = build_profile(
        name="Alex",
        age=30.0,
        weight=150.5,
        height="5'10\"",
        gender="Female",
        activity_level="Active",
        experience_level="Beginner",
        fitness_goal="Build muscle",
        time_frame="2 weeks",
        equipment_access=["Home dumbbells"],
        location="Home",
        days_available=3.0,
        injuries="  no overhead pressing  ",
    )
    assert profile["age"] == 30
    assert profile["days_available"] == 3
    assert profile["weight"] == 150.5
    assert profile["equipment_access"] == ["Home dumbbells"]
    assert profile["injuries"] == "no overhead pressing"
