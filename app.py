import gradio as gr
from agent import InterviewAgent


def start_interview(api_key: str):
    if not api_key or not api_key.startswith("sk-"):
        return ([{"role": "assistant", "content": "❌ Invalid API key"}]), None

    agent = InterviewAgent(api_key=api_key)
    first_question = agent.step()

    history = [{"role": "assistant", "content": first_question}]
    return history, agent


def continue_interview(user_message, history, agent: InterviewAgent):
    if agent is None:
        history.append({"role": "assistant", "content": "❌ Start the interview first"})
        return history, agent

    if user_message:
        history.append({"role": "user", "content": user_message})
        reply = agent.step(user_message)
        history.append({"role": "assistant", "content": reply})
    return history, agent


with gr.Blocks(title="AI Technical Interview Agent") as demo:
    gr.Markdown("## 🤖 AI Technical Interview Agent (Senior Level)")

    api_key_input = gr.Textbox(
        label="OpenAI API Key",
        type="password",
        placeholder="sk-..."
    )

    chatbot = gr.Chatbot(label="Interview", height=450)

    user_input = gr.Textbox(
        label="Your answer",
        lines=4,
        placeholder="Explain your reasoning clearly..."
    )

    agent_state = gr.State()

    with gr.Row():
        start_btn = gr.Button("Start interview")
        send_btn = gr.Button("Send answer")

    start_btn.click(
        start_interview,
        inputs=[api_key_input],
        outputs=[chatbot, agent_state]
    )

    send_btn.click(
        continue_interview,
        inputs=[user_input, chatbot, agent_state],
        outputs=[chatbot, agent_state]
    )

demo.launch()
