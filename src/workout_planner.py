"""Entry point for the workout planner Streamlit app."""

from __future__ import annotations

import logging

from ui import WorkoutPlannerUI

logging.basicConfig(level=logging.INFO)


def main() -> None:
    WorkoutPlannerUI().run()


if __name__ == "__main__":
    main()
