"""Streamlit UI for the workout planner."""

from __future__ import annotations

import json
import logging

import streamlit as st

from groq_client import GroqWorkoutClient
from validation import build_profile, validate_inputs

logger = logging.getLogger(__name__)


class WorkoutPlannerUI:
    """Streamlit intake form and result panel."""

    def __init__(self, client: GroqWorkoutClient | None = None) -> None:
        self.client = client or GroqWorkoutClient()

    def run(self) -> None:
        st.set_page_config(layout="wide")
        st.markdown("**Welcome to the Workout Planner!**")

        left, right = st.columns(2)
        with left:
            form = self._render_form()
            pressed = st.button("Generate Workout Plan")

        errors = validate_inputs(
            form["name"],
            form["age"],
            form["weight"],
            form["equipment_access"],
            form["injuries"],
        )
        profile = build_profile(**form)
        profile_json = json.dumps(profile)

        if pressed:
            with right:
                self._render_result(errors, profile_json)

    def _render_form(self) -> dict:
        name = st.text_input("Enter your name")
        age = st.number_input("Enter your age")
        weight = st.number_input("Enter your weight")
        height = st.text_input("Enter your height in feet and inches", value="5'10\"")
        gender = st.selectbox("Select your gender", ["Male", "Female"])
        fitness_goal = st.selectbox(
            "Select your fitness goal",
            ["Build muscle", "Lose fat", "General fitness", "Improve endurance"],
        )
        experience_level = st.selectbox(
            "Select your training experience",
            ["Beginner", "Intermediate", "Advanced"],
        )
        activity_level = st.selectbox(
            "Select your activity level",
            ["Sedentary", "Lightly active", "Moderately active", "Very active"],
        )
        time_frame = st.selectbox(
            "Select your time frame",
            ["1 week", "2 weeks", "3 weeks", "4 weeks"],
        )
        location = st.selectbox("Select your location", ["Home", "Gym"])
        days_available = st.slider(
            "Select the number of days available weekly to workout", 1, 7, 3
        )
        equipment_access = st.multiselect(
            "Select your equipment access",
            ["No equipment", "Home dumbbells", "Full gym"],
        )
        if "No equipment" in equipment_access and "Full gym" in equipment_access:
            st.error("No equipment and Full gym can't both be selected.")
        injuries = st.text_area(
            "Enter your injuries or limitations",
            placeholder=(
                "Examples: None · bad knees · back pain · no overhead pressing"
            ),
            help=(
                "Free text is allowed. Write None if you have no limitations, "
                "or describe any injuries/movement restrictions."
            ),
        )
        return {
            "name": name,
            "age": age,
            "weight": weight,
            "height": height,
            "gender": gender,
            "activity_level": activity_level,
            "experience_level": experience_level,
            "fitness_goal": fitness_goal,
            "time_frame": time_frame,
            "equipment_access": equipment_access,
            "location": location,
            "days_available": days_available,
            "injuries": injuries,
        }

    def _render_result(self, errors: list[str], profile_json: str) -> None:
        if errors:
            for err in errors:
                st.error(err)
            return

        plan, error_code = self.client.generate_workout_plan(profile_json)
        if plan:
            st.write(
                f"<div style='border: 1px solid black; padding: 10px;'>{plan}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.error(self.client.message_for(error_code))
