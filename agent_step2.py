import asyncio
import os
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import List
from pydantic import BaseModel, Field
from agents import (
    Agent, Runner, function_tool,
    OpenAIChatCompletionsModel, AsyncOpenAI,
    set_tracing_disabled
)

# ------------------------------------------------------------
# 1. Load environment variables and disable tracing (optional)
# ------------------------------------------------------------
load_dotenv()
set_tracing_disabled(True)  # turn off tracing for cleaner output

# ------------------------------------------------------------
# 2. Configure the Gemini client
#    Ensure GEMINI_API_KEY is defined in your .env file
# ------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY must be set in your .env file")

# Create an AsyncOpenAI client pointing at the Gemini endpoint
external_client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url=BASE_URL)

# Wrap the Gemini model in an OpenAIChatCompletionsModel
# Replace "gemini-2.5-flash" with the specific Gemini model you have access to
model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client
)

# ------------------------------------------------------------
# 3. Define tools with plain text output
# ------------------------------------------------------------

@function_tool
def get_exercise_info(muscle_group: str) -> str:
    """Get a list of exercises for a specific muscle group (plain text response)"""
    exercise_data = {
        "chest": [
            "Push-ups: 3 sets of 10-15 reps",
            "Bench Press: 3 sets of 8-12 reps",
            "Chest Flyes: 4 sets of 12-15 reps",
            "Incline Push-ups: 3 sets of 10-15 reps"
        ],
        "back": [
            "Pull-ups: 3 sets of 6-10 reps",
            "Bent-over Rows: 3 sets of 8-12 reps",
            "Lat Pulldowns: 3 sets of 10-12 reps",
            "Superman Holds: 3 sets of 30 seconds"
        ],
        "legs": [
            "Squats: 3 sets of 10-15 reps",
            "Lunges: 3 sets of 10 per leg",
            "Calf Raises: 3 sets of 15-20 reps",
            "Glute Bridges: 3 sets of 15 reps"
        ],
        "arms": [
            "Bicep Curls: 3 sets of 10-12 reps",
            "Tricep Dips: 3 sets of 10-15 reps",
            "Hammer Curls: 3 sets of 10-12 reps",
            "Overhead Tricep Extensions: 3 sets of 10-12 reps"
        ],
        "core": [
            "Planks: 3 sets of 30-60 seconds",
            "Crunches: 3 sets of 15-20 reps",
            "Russian Twists: 3 sets of 20 total reps",
            "Mountain Climbers: 3 sets of 20 total reps"
        ]
    }

    muscle_group = muscle_group.lower()
    if muscle_group in exercise_data:
        exercises = exercise_data[muscle_group]
        return f"For {muscle_group} training, complete the following exercises:\n" + "\n".join(exercises) + "\nRest for 60-90 seconds between sets."
    else:
        return f"Exercise information for {muscle_group} is not available."

@function_tool
def calculate_calories(goal: str, weight_kg: float, height_cm: float, age: int, gender: str) -> str:
    """Calculate daily calorie needs and macronutrient breakdown."""
    # Calculate BMR (Basal Metabolic Rate) using Mifflin-St Jeor Equation
    if gender.lower() in ['male', 'm']:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

    tdee = bmr * 1.55  # moderate activity assumption
    goal_lower = goal.lower()
    calorie_target = (
        tdee - 500 if goal_lower == "weight loss"
        else tdee + 300 if goal_lower == "muscle gain"
        else tdee
    )

    if goal_lower == "weight loss":
        protein_pct, fat_pct, carb_pct = 0.40, 0.30, 0.30
    elif goal_lower == "muscle gain":
        protein_pct, fat_pct, carb_pct = 0.30, 0.25, 0.45
    else:
        protein_pct, fat_pct, carb_pct = 0.30, 0.30, 0.40

    # Convert macro calories to grams
    protein_grams = round((calorie_target * protein_pct) / 4)
    fat_grams = round((calorie_target * fat_pct) / 9)
    carb_grams = round((calorie_target * carb_pct) / 4)

    return f"Your daily calorie target for {goal} is {round(calorie_target)} kcal. " \
           f"Suggested macros (grams): protein {protein_grams}, fat {fat_grams}, carbs {carb_grams}."

# ------------------------------------------------------------
# 4. Define your agent using the Gemini-backed model
# ------------------------------------------------------------
fitness_agent = Agent(
    name="Fitness Coach with Tools",
    instructions="""You are a fitness coach who creates workout plans and provides nutrition advice.
    Use get_exercise_info to find exercises for specific muscle groups.
    Use calculate_calories to provide nutrition guidance.""",
    model=model,
    tools=[get_exercise_info, calculate_calories],
    
)

# ------------------------------------------------------------
# 5. Run the agent
# ------------------------------------------------------------
async def main():
    queries = [
        "What are some good chest exercises I can do at home?",
        "I'm 30 years old, male, 175cm tall, and weigh 80kg. How many calories should I eat to lose weight?"
    ]
    for query in queries:
        print("\n" + "#"*50)
        print(f"QUERY: {query}")
        print("="*50)
        result = await Runner.run(fitness_agent, query)
        print("\nRESPONSE:")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
