# 💪 AI Fitness & Nutrition Coach

## Project Overview

The AI Fitness & Nutrition Coach is a Streamlit-based application that provides personalized workout and nutrition plans, including detailed meal plans, powered by advanced AI agents. This project aims to offer users a comprehensive and interactive platform to achieve their fitness and health goals.

## Features

- **Customized Workout Plans:** Generate workout routines tailored to specific muscle groups and fitness goals.
- **Personalized Nutrition Plans:** Calculate daily calorie and macronutrient targets based on individual metrics (age, gender, weight, height) and fitness goals (weight loss, muscle gain, maintenance).
- **Detailed Meal Plans:** Receive comprehensive daily or weekly meal suggestions considering dietary preferences and restrictions.
- **Intelligent Agent Routing:** Utilizes specialized AI agents (Workout Specialist, Nutrition Specialist, Meal Plan Specialist) to handle specific user queries.
- **Safety Guardrails:** Incorporates input guardrails to prevent unsafe or unrealistic goal settings.
- **Conversational Follow-Up:** Engage in a continuous dialogue with the AI coach for further questions and adjustments.

## Project Structure

- `main.py`: The main Streamlit application file that orchestrates the user interface, agent interactions, and displays results.
- `requirements.txt`: Lists all the Python dependencies required to run the project.
- `agent_step1.py`, `agent_step2.py`, `agent_step3.py`, `agent_step4.py`: These files likely represent different stages or examples of agent development and configuration within the project. `agent_step1.py` provides a basic example of setting up a fitness agent with structured output.

## Setup and Installation

To set up and run the AI Fitness & Nutrition Coach locally, follow these steps:

### Prerequisites

- Python 3.8+
- `pip` (Python package installer)

### 1. Clone the Repository

```bash
git clone https://github.com/your-repo/fitness-and-nutrition-agent.git
cd fitness-and-nutrition-agent
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

This project uses the Gemini API. You need to set your `GEMINI_API_KEY` in a `.env` file in the root directory of the project.

Create a file named `.env` in the `fitness-and-nutrition-agent` directory and add your API key:

```
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Replace `"YOUR_GEMINI_API_KEY"` with your actual Gemini API key.

## How to Run the Application

Once the setup is complete, you can run the Streamlit application:

```bash
streamlit run main.py
```

This command will open the application in your default web browser. If it doesn't open automatically, you can access it at `http://localhost:8501`.

## Usage Examples

1.  **Generate Workout Plan:**
    - Select your `Age`, `Gender`, `Weight`, `Height`, and `Goal`.
    - Choose `Target Muscles` (e.g., "Chest", "Legs").
    - Click "🧠 Generate My AI Plan".

2.  **Generate Meal Plan:**
    - Select your `Age`, `Gender`, `Weight`, `Height`, and `Goal`.
    - Click "🍎 Generate Meal Plan".

3.  **Conversational Follow-Up:**
    - After generating a plan, use the "💬 Ask Your Coach Anything Else" input box to ask follow-up questions (e.g., "What are some good exercises for beginners?", "Can you suggest a vegetarian meal for dinner?").

## Future Enhancements / Roadmap

- Integration with more advanced fitness tracking APIs.
- Support for custom dietary restrictions and allergies in meal plans.
- User authentication and profile management.
- Progress tracking and visualization dashboards.
- Exporting plans to PDF or other formats.
- Expanding the range of exercises and meal options.