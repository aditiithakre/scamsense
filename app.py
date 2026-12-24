import gradio as gr

from analyzer.llm import explain

BADGES = {
    "safe": ("🟢", "Looks safe"),
    "suspicious": ("🟠", "Suspicious"),
    "likely_scam": ("🔴", "Likely scam"),
}


def analyze(message: str, language: str) -> str:
    if not message or not message.strip():
        return "Please paste a message first."
    try:
        result = explain(message, language)
    except Exception as e:
        return f"Something went wrong: {e}"

    icon, label = BADGES.get(result.get("risk_level"), ("⚪", "Unknown"))
    out = f"## {icon} {label}\n\n{result.get('summary', '')}\n\n"

    flags = result.get("red_flags", [])
    if flags:
        out += "### Red flags\n"
        out += "\n".join(f"- **{f.get('flag', '')}**: {f.get('explanation', '')}" for f in flags)
        out += "\n\n"

    steps = result.get("what_to_do", [])
    if steps:
        out += "### What to do\n"
        out += "\n".join(f"- {s}" for s in steps)
        out += "\n\n"

    out += "_This is guidance, not a guarantee. When in doubt, contact the company on its official number._"
    return out


with gr.Blocks(title="ScamSense") as demo:
    gr.Markdown("# ScamSense\nPaste a suspicious SMS, WhatsApp or email message to check whether it's a scam.")
    message = gr.Textbox(label="Message", lines=6, placeholder="Paste the message here...")
    language = gr.Dropdown(["English", "Hindi", "Arabic"], value="English", label="Explain in")
    button = gr.Button("Check message", variant="primary")
    output = gr.Markdown()
    button.click(analyze, inputs=[message, language], outputs=output)

if __name__ == "__main__":
    demo.launch()