"""Business rules and input validation for the workout planner."""

from __future__ import annotations

import re
from typing import Any


def validate_inputs(
    name: str,
    age: float | int,
    weight: float | int,
    equipment_access: list[str],
    injuries: list[str],
) -> list[str]:
    """Validate intake-form fields. Returns a list of error messages (empty if valid)."""
    errors: list[str] = []

    if not name or not name.strip():
        errors.append("Please enter a valid name.")
    elif not re.match(r"^[A-Za-z]", name.strip()):
        errors.append(
            "Name must start with an alphabet letter "
            "(cannot start with a number, space, or special character)."
        )

    if age <= 0 or age > 120:
        errors.append("Please enter a realistic age between 1 and 120.")

    if weight <= 0 or weight > 500:
        errors.append("Weight must be between 1 and 500 pounds.")

    if not equipment_access:
        errors.append("Equipment access is required.")
    elif "No equipment" in equipment_access and "Full gym" in equipment_access:
        errors.append("Choose either No equipment or Full gym, not both.")

    if not injuries:
        errors.append("Provide your injuries or mention none")
    elif "None" in injuries and len(injuries) > 1:
        errors.append("Choose either None or specific injuries, not both.")

    return errors


def build_profile(
    name: str,
    age: float | int,
    weight: float | int,
    height: str,
    gender: str,
    activity_level: str,
    experience_level: str,
    fitness_goal: str,
    time_frame: str,
    equipment_access: list[str],
    location: str,
    days_available: float | int,
    injuries: list[str],
) -> dict[str, Any]:
    """Build the JSON-serializable user profile dict."""
    return {
        "name": name,
        "age": int(age),
        "weight": weight,
        "height": height,
        "gender": gender,
        "activity_level": activity_level,
        "experience_level": experience_level,
        "fitness_goal": fitness_goal,
        "time_frame": time_frame,
        "equipment_access": equipment_access,
        "location": location,
        "days_available": int(days_available),
        "injuries": injuries,
    }
