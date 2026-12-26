import os 

import gradio as gr

from analyzer.pipeline import analyze_message

TEXT = {
    "English": {
        "labels": {"safe": "Looks safe", "suspicious": "Suspicious", "likely_scam": "Likely scam"},
        "red_flags": "Red flags", "what_to_do": "What to do", "checks": "Automatic checks",
        "disclaimer": "This is guidance, not a guarantee. When in doubt, contact the company on its official number.",
    },
    "Hindi": {
        "labels": {"safe": "सुरक्षित लगता है", "suspicious": "संदिग्ध", "likely_scam": "संभवतः धोखाधड़ी"},
        "red_flags": "चेतावनी के संकेत", "what_to_do": "अब क्या करें", "checks": "स्वचालित जाँच",
        "disclaimer": "यह केवल मार्गदर्शन है, गारंटी नहीं। संदेह होने पर कंपनी के आधिकारिक नंबर पर संपर्क करें।",
    },
    "Arabic": {
        "labels": {"safe": "يبدو آمناً", "suspicious": "مشبوه", "likely_scam": "على الأرجح احتيال"},
        "red_flags": "علامات التحذير", "what_to_do": "ماذا تفعل", "checks": "الفحوصات التلقائية",
        "disclaimer": "هذه إرشادات وليست ضماناً. عند الشك، تواصل مع الشركة عبر رقمها الرسمي.",
    },
}
ICONS = {"safe": "🟢", "suspicious": "🟠", "likely_scam": "🔴"}


def analyze(message: str, language: str) -> str:
    if not message or not message.strip():
        return "Please paste a message first."
    try:
        result = analyze_message(message, language)
    except Exception as e:
        return f"Something went wrong: {e}"

    t = TEXT[language]
    level = result.get("risk_level", "")
    out = f"## {ICONS.get(level, '⚪')} {t['labels'].get(level, level)}\n\n{result.get('summary', '')}\n\n"

    flags = result.get("red_flags", [])
    if flags:
        out += f"### {t['red_flags']}\n"
        out += "\n".join(f"- **{f.get('flag', '')}**: {f.get('explanation', '')}" for f in flags)
        out += "\n\n"

    steps = result.get("what_to_do", [])
    if steps:
        out += f"### {t['what_to_do']}\n"
        out += "\n".join(f"- {s}" for s in steps)
        out += "\n\n"

    findings = result["all_findings"]
    if findings:
        out += f"### {t['checks']}\n"
        out += "\n".join(f"- {f['description']} (`{f['matched_text']}`)" for f in findings)
        out += "\n\n"

    out += f"_{t['disclaimer']}_"
    return out


with gr.Blocks(title="ScamSense") as demo:
    gr.Markdown("# ScamSense\nPaste a suspicious SMS, WhatsApp or email message to check whether it's a scam.")
    message = gr.Textbox(label="Message", lines=6, placeholder="Paste the message here...")
    language = gr.Dropdown(["English", "Hindi", "Arabic"], value="English", label="Explain in")
    button = gr.Button("Check message", variant="primary")
    output = gr.Markdown()
    button.click(analyze, inputs=[message, language], outputs=output)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))