
import os
import gradio as gr
from groq import Groq

# 1. Connect to Groq API using Hugging Face Secret
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("Please configure GROQ_API_KEY in Space Secrets.")

client = Groq(api_key=GROQ_API_KEY)


# 2. Generate personalized learning roadmap
def generate_roadmap(skill, level, duration, hours_per_day, days_per_week):

    if not skill or not skill.strip():
        return "Please enter the skill you want to learn."

    if not duration or not duration.strip():
        return "Please enter your target completion duration."

    weekly_hours = hours_per_day * days_per_week

    prompt = f"""
    You are an expert AI learning advisor.

    Generate a personalized and practical learning roadmap.

    USER DETAILS:
    Skill: {skill}
    Current Level: {level}
    Completion Duration: {duration}
    Study Hours Per Day: {hours_per_day}
    Study Days Per Week: {days_per_week}
    Weekly Study Hours: {weekly_hours}

    REQUIREMENTS:

    1. Analyze the user's current knowledge.
    2. Create a realistic learning roadmap.
    3. Divide the roadmap into phases and weeks.
    4. Include learning topics and objectives.
    5. Recommend useful learning materials.
    6. Include genuine resource URLs when confident.
    7. Include practical exercises and assignments.
    8. Include mini-projects and a final capstone project.
    9. Create a weekly study timetable.
    10. Include milestones and progress evaluation.
    11. Respect the user's available study hours.
    12. Do not include topics the user already knows
        unless they are needed for revision.

    OUTPUT FORMAT:

    # Personalized Learning Roadmap
    ## Learning Overview
    ## Expected Learning Outcomes
    ## Learning Phases
    ## Week-by-Week Study Plan
    ## Recommended Learning Resources
    ## Practical Assignments and Projects
    ## Final Capstone Project
    ## Progress Evaluation
    ## Tips for Successful Learning

    Make the plan specific, actionable and achievable.
    """

    try:

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional AI learning advisor."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.6,
            max_completion_tokens=6000
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error generating roadmap: {str(e)}"


# 3. Create Gradio interface
with gr.Blocks(
    theme=gr.themes.Soft(),
    title="AI Skill Roadmap Generator"
) as demo:

    gr.Markdown(
        """
        # 🎓 AI Skill Roadmap Generator

        Learn any skill through a personalized,
        step-by-step learning plan.
        """
    )

    with gr.Row():

        with gr.Column():

            skill = gr.Textbox(
                label="Skill You Want to Learn",
                placeholder="e.g. Machine Learning"
            )

            level = gr.Dropdown(
                choices=[
                    "Beginner",
                    "Intermediate",
                    "Have good knowledge"
                ],
                value="Beginner",
                label="Current Skill Level"
            )

            duration = gr.Textbox(
                label="Target Completion Duration",
                placeholder="e.g. 3 months"
            )

            hours_per_day = gr.Slider(
                minimum=1,
                maximum=12,
                value=2,
                step=1,
                label="Study Hours Per Day"
            )

            days_per_week = gr.Dropdown(
                choices=[1, 2, 3, 4, 5, 6, 7],
                value=5,
                label="Study Days Per Week"
            )

            generate_btn = gr.Button(
                "Generate My Learning Roadmap",
                variant="primary"
            )

        with gr.Column():

            output = gr.Markdown(
                "Your personalized roadmap will appear here."
            )

    generate_btn.click(
        fn=generate_roadmap,
        inputs=[
            skill,
            level,
            duration,
            hours_per_day,
            days_per_week
        ],
        outputs=output
    )

# 4. Launch application
if __name__ == "__main__":
    demo.launch()
