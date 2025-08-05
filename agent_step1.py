import asyncio
import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from agents import Agent, Runner
from agents import set_tracing_disabled
from agents import OpenAIChatCompletionsModel, AsyncOpenAI, ModelSettings

# ------------------------------------------------------------
# 1. Load environment variables and disable tracing (optional)
# ------------------------------------------------------------
load_dotenv()
set_tracing_disabled(disabled=True)

# ------------------------------------------------------------
# 2. Configure Gemini client
#    Make sure GEMINI_API_KEY is set in your .env file
# ------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY must be set in your .env file")

# Instantiate an AsyncOpenAI client that points at Gemini
external_client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url=BASE_URL)

# Wrap the Gemini model in OpenAIChatCompletionsModel
# Replace "gemini-2.5-flash" with the specific Gemini model you have access to
model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client
)

# ------------------------------------------------------------
# 3. Define a structured output model for workout plans
# ------------------------------------------------------------
class WorkoutPlan(BaseModel):
    """Workout recommendation with exercises and details"""
    focus_area: str = Field(description="Primary focus of the workout (e.g., 'upper body', 'cardio')")
    difficulty: str = Field(description="Difficulty level (Beginner, Intermediate, Advanced)")
    exercises: list[str] = Field(description="List of recommended exercises")
    notes: str = Field(description="Additional notes or form tips")

# ------------------------------------------------------------
# 4. Create the fitness agent using the Gemini-backed model
# ------------------------------------------------------------
fitness_agent = Agent(
    name="Basic Fitness Coach",
    instructions="""
    You are a fitness coach who creates workout plans for users based on their goals.
    
    When a user asks for workout recommendations:
    1. Determine their fitness goal (weight loss, muscle gain, endurance, etc.)
    2. Consider any information they provide about their fitness level
    3. Create an appropriate workout plan with exercises that match their goal
    4. Include form tips and safety notes
    
    Your responses should be practical, safe, and tailored to the user's needs.
    """,
    model=model,
    output_type=WorkoutPlan,   # this
    # Optional: specify model settings, e.g. temperature
    # model_settings=ModelSettings(temperature=0.7)
)

# ------------------------------------------------------------
# 5. Run the agent asynchronously
# ------------------------------------------------------------
async def main():
    query = "I want to build some muscle in my upper body. I'm a beginner and don't have much equipment."
    print("\n" + "*"*50)
    print(f"QUERY: {query}")
    print("="*50)

    result = await Runner.run(fitness_agent, query)
    print("\nSTRUCTURED RESPONSE:")
    print(result.final_output)
    print("\n" + "#"*50)
    print("\nNOTES:")
    print(result.final_output.notes)

if __name__ == "__main__":
    asyncio.run(main())
