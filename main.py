from dotenv import load_dotenv
import streamlit as st
import asyncio, os, re
from dataclasses import dataclass
from typing import List
from agents import (
    Agent, Runner, function_tool,
    AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled,
    input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
)
import matplotlib.pyplot as plt
import io
from fpdf import FPDF
import base64

load_dotenv()

# ─────────────── Page Setup ───────────────
st.set_page_config(page_title="AI Fitness Coach", layout="wide")


st.title("💪 Your AI Fitness & Nutrition Coach")
st.caption("Customized workout and diet plans, powered by AI.")

# Sidebar user input
with st.sidebar:
    st.header("🔧 Personalize Your Plan")
    age = st.number_input("Age", 12, 99, 30)
    gender = st.selectbox("Gender", ["male", "female"])
    weight = st.number_input("Weight (kg)", 30.0, 200.0, 70.0)
    height = st.number_input("Height (cm)", 120.0, 230.0, 170.0)
    goal = st.selectbox("Goal", ["Weight Loss", "Muscle Gain", "Maintenance"])
    muscles = st.multiselect("Target Muscles", ["Chest", "Back", "Legs", "Arms", "Core"])
    submitted = st.button("🧠 Generate My AI Plan")
    mealplan_submitted = st.button("🍎 Generate Meal Plan")

# ─────────────── Setup Gemini Model ───────────────
set_tracing_disabled(True)
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.error("Please set GEMINI_API_KEY in your .env file")
    st.stop()

client = AsyncOpenAI(api_key=API_KEY, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
llm = OpenAIChatCompletionsModel(model="gemini-2.5-flash", openai_client=client)

# ─────────────── Tools ───────────────
@function_tool
def get_exercise_info(muscle_group: str) -> str:
    plans = {
        "chest": ["Push‑ups: 3×10‑15", "Bench Press: 3×8‑12", "Flyes: 3×12‑15"],
        "back":  ["Pull‑ups: 3×6‑10", "Rows: 3×8‑12", "Lat Pulldowns: 3×10‑12"],
        "legs":  ["Squats: 3×10‑15", "Lunges: 3×10/leg", "Calf Raises: 3×15‑20"],
        "arms":  ["Bicep Curls: 3×10‑12", "Tricep Dips: 3×10‑15", "Hammer Curls: 3×10‑12"],
        "core":  ["Planks: 3×30‑60 sec", "Crunches: 3×15‑20", "Russian Twists: 3×20"]
    }
    mg = muscle_group.lower()
    return (f"Workout Plan — {mg.title()} (Intermediate):\n" +
            "\n".join(plans.get(mg, [])) +
            ("\nRest 60‑90 sec between sets." if mg in plans else f"No info for '{muscle_group}'."))

@function_tool
def calculate_calories(goal: str, weight: float, height: float, age: int, gender: str) -> str:
    bmr = 10*weight + 6.25*height - 5*age + (5 if gender.startswith("m") else -161)
    tdee = bmr * 1.55
    gl = goal.lower()
    if gl == "weight loss":
        target, p,f,c = tdee - 500, 0.4,0.3,0.3
    elif gl == "muscle gain":
        target, p,f,c = tdee + 300, 0.3,0.25,0.45
    else:
        target, p,f,c = tdee, 0.3,0.3,0.4
    prot = round(target*p/4); fat = round(target*f/9); carb = round(target*c/4)
    return f"Nutrition Plan:\nCalories: {round(target)} kcal\nProtein: {prot} g | Fat: {fat} g | Carbs: {carb} g"

# ─────────────── Guardrail & Context ───────────────
@dataclass
class UserContext:
    age: int
    gender: str
    weight: float
    height: float
    goal: str

@input_guardrail(name="Goal Safety Check")
async def goal_guardrail(ctx, agent, user_input: str) -> GuardrailFunctionOutput:
    m = re.search(r"lose\s+(\d+)\s+pounds\s+in\s+(\d+)\s+weeks", user_input.lower())
    if m:
        rate = int(m.group(1)) / int(m.group(2))
        if rate > 2:
            return GuardrailFunctionOutput(
                output_info=f"Unsafe goal: {rate:.1f} lb/week > 2 lb/week",
                tripwire_triggered=True
            )
    return GuardrailFunctionOutput(output_info=None, tripwire_triggered=False)

# ─────────────── Agents Setup ───────────────
# --- Meal Plan Agent ---
meal_plan_agent = Agent(
    name="Meal Plan Specialist",
    instructions="""
    You are a meal plan specialist. Create detailed daily or weekly meal plans for users.
    Consider their fitness goal, dietary preference, and any restrictions.
    Provide meal suggestions for breakfast, lunch, dinner, and snacks.
    """,
    model=llm
)

workout_agent = Agent(name="Workout Specialist",
                      instructions="Create workout plans via get_exercise_info.",
                      model=llm, tools=[get_exercise_info])
nutrition_agent = Agent(name="Nutrition Specialist",
                        instructions="Create nutrition plans via calculate_calories.",
                        model=llm, tools=[calculate_calories])
fitness_agent = Agent[UserContext](
    name="Fitness Coach",
    instructions="""
    Route to specialist or answer directly.
    When users ask about WORKOUTS, hand off to the workout specialist.
    When users ask about DIET or NUTRITION, hand off to the nutrition specialist.
    When users ask specifically for a MEAL PLAN, hand off to the meal plan specialist.
    For general fitness questions, answer directly.
    """,
    model=llm, tools=[get_exercise_info, calculate_calories],
    handoffs=[workout_agent, nutrition_agent, meal_plan_agent],
    input_guardrails=[goal_guardrail]
)


# ─────────────── Execute Agent & Display ───────────────
# Always define ctx so it's available for followup and initial queries
ctx = UserContext(age, gender, weight, height, goal)

if submitted:
    muscles_text = ", ".join(muscles) if muscles else "general"
    user_info = (
        f"User Info: Age: {age}, Gender: {gender}, Weight: {weight}kg, Height: {height}cm, Goal: {goal}. "
        f"Target Muscles: {muscles_text}."
    )
    query = f"{user_info}\n"
    with st.spinner("🤖 Your coach is preparing your custom plan..."):
        try:
            result = asyncio.run(Runner.run(fitness_agent, input=query, context=ctx))
            response = result.final_output
            st.subheader("🏋️‍♂️ Personalized Workout & Nutrition Plan")
            st.text(response)
        except InputGuardrailTripwireTriggered as e:
            st.error(f"⚠️ Blocked: {e.guardrail_output.output_info}")

# --- Meal Plan UI ---
if mealplan_submitted:
    user_info = (
        f"User Info: Age: {age}, Gender: {gender}, Weight: {weight}kg, Height: {height}cm, Goal: {goal}. "
        f"Please generate a detailed meal plan for me."
    )
    with st.spinner("🍎 Your meal plan is being prepared..."):
        try:
            result = asyncio.run(Runner.run(fitness_agent, input=user_info, context=ctx))
            response = result.final_output
            st.subheader("🍎 Personalized Meal Plan")
            st.text(response)
        except InputGuardrailTripwireTriggered as e:
            st.error(f"⚠️ Blocked: {e.guardrail_output.output_info}")

# ─────────────── Conversational Follow-Up ───────────────
st.markdown("---")
st.subheader("💬 Ask Your Coach Anything Else")
followup = st.text_input("Type your question:")
if followup:
    # Always prepend user info to followup
    user_info = (
        f"User Info: Age: {age}, Gender: {gender}, Weight: {weight}kg, Height: {height}cm, Goal: {goal}. "
        f"Target Muscles: {', '.join(muscles) if muscles else 'general'}."
    )
    full_followup = f"{user_info}\n{followup}"
    try:
        result = asyncio.run(Runner.run(fitness_agent, input=full_followup, context=ctx))
        st.success("Here's what your coach says:")
        st.text(result.final_output)
    except InputGuardrailTripwireTriggered:
        st.error("⚠️ Blocked: Unsafe input.")

# --- Custom Footer ---
st.markdown("""
<hr style='margin-top:2em;margin-bottom:0.5em;border:1px solid #eaeaea;'>
<div style='text-align:center; color: #888; font-size: 0.95em; padding-bottom: 1em;'>
  © 2025 Your AI Fitness & Nutrition Coach &nbsp;|&nbsp; Built with Streamlit
</div>
""", unsafe_allow_html=True)
