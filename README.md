# ScamSense 🛡️

**Paste a suspicious message and instantly learn if it's a scam, with the red flags explained in English, Hindi or Arabic.**

🔗 **Live demo:** https://scamsense-q035.onrender.com
*(Free hosting: the first load can take about a minute while the server wakes up.)*

Built solo for **ForgeHacks December 2026** (AI for Social Good).

![ScamSense detecting a fake bank message](docs/scam-result.png)

---

## The problem

Fake bank alerts, "update your KYC" texts, parcel-fee messages and fake job offers trick millions of people every year, especially older family members and first-time smartphone users. Existing spam filters just say "spam" without explaining *why*, and most security tools are built for experts.

**ScamSense gives anyone a clear verdict and a plain-language explanation, in their own language.**

## Features

- 🔴🟠🟢 **Clear verdict:** Safe, Suspicious or Likely scam
- 🚩 **Red flags explained simply**, e.g. "Real banks never ask for your OTP"
- 🔗 **Link checks:** catches fake brand websites (`sbi-kyc-update...`), lookalike spellings (`paytrn` vs `paytm`), link shorteners and risky domain endings
- 🌐 **Three languages:** English, Hindi and Arabic
- ✅ **Recognises genuine messages:** real OTP messages and official links are marked safe
- 🛟 **Works even if the AI is down:** falls back to a verdict from its own checks
- 🔍 **Transparent:** shows exactly which automatic checks fired and the words that triggered them

## How it works

The key design choice: **code gathers hard evidence first, then the AI explains it.** The AI never decides alone.

```mermaid
flowchart TD
    A[User pastes a message] --> B[Rule checks<br/>OTP requests, urgency, money, KYC]
    A --> C[Link checks<br/>fake brands, lookalikes, shorteners]
    B --> D[Evidence + risk score]
    C --> D
    D --> E{Gemini available?}
    E -- Yes --> F[Gemini weighs the evidence<br/>and explains the verdict<br/>in English / Hindi / Arabic]
    E -- No --> G[Verdict from the checks only]
    F --> H[Safety net:<br/>never show 'safe' when the checks<br/>are confident it's a scam]
    G --> H
    H --> I[Result shown to the user]
```

1. **Rule checks** (`analyzer/rules.py`): weighted regex patterns for classic scam signals such as requests to share an OTP, urgency or threats, prizes, payment requests and KYC updates, plus *safe signals* like "do not share this code".
2. **Link checks** (`analyzer/links.py`): extracts every web address, finds its real domain with `tldextract` (so `sbi.co.in.verify-kyc.xyz` is read as `verify-kyc.xyz`), compares it with a list of official brand domains, and uses `rapidfuzz` similarity to catch lookalikes.
3. **AI explanation** (`analyzer/llm.py`): Google Gemini gets the message *and* the evidence, understands context the rules can't (a bank *sending* you an OTP vs a scammer *asking* for it), and returns a structured JSON verdict in the chosen language. If one model is busy, it automatically tries backup models.
4. **Pipeline** (`analyzer/pipeline.py`): runs the checks, calls the AI, applies the safety net, and falls back to a rules-only verdict if the AI is unavailable.

**Why not just ask an AI?** LLMs can be inconsistent and can be fooled by clever wording. Fixed rules give the same, explainable evidence every time; the AI adds understanding and friendly explanations. Each does what it's best at.

## Test results

On a hand-written test set of 15 messages (10 common scam types and 5 genuine messages):

| Metric | Result |
|---|---|
| Scams caught | **10 / 10** |
| False alarms on genuine messages | **0 / 5** |

The scam types include fake KYC updates, lookalike payment links, parcel and customs fees, electricity cut-off threats, fake job offers, prize scams, fake customer care, tax-refund scams and the "Hi Mum, new number" scam. Genuine messages include a real-format OTP, a bank debit alert and an official Amazon link.

Run it yourself: `python evaluate.py` (test messages are in `tests/test_messages.csv`).

## More screenshots

| Hindi explanation | Genuine message marked safe |
|---|---|
| ![Hindi result](docs/hindi-result.png) | ![Safe result](docs/safe-result.png) |

## Tech stack

- **Python 3**, **Gradio** (UI)
- **Google Gemini API** (free tier), with automatic model fallback
- **tldextract** (domain parsing), **rapidfuzz** (lookalike detection)
- **Render** (free hosting)

## Run it locally

```bash
git clone https://github.com/aditiithakre/scamsense.git
cd scamsense
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```text
GEMINI_API_KEY=your_key_from_aistudio.google.com
GEMINI_MODEL=gemini-3.5-flash-lite
```

Then run `python app.py` and open http://127.0.0.1:7860.

## Project structure

```text
scamsense/
├── app.py                # Gradio UI
├── analyzer/
│   ├── rules.py          # rule-based scam signals
│   ├── links.py          # link and lookalike-domain checks
│   ├── llm.py            # Gemini prompt, call and model fallback
│   └── pipeline.py       # runs checks, calls AI, safety net, fallback
├── data/brands.json      # official brand domains
├── tests/test_messages.csv
└── evaluate.py           # runs the test set and prints accuracy
```

## Privacy and safety

- ScamSense **never opens or visits links**. It only inspects the address text.
- Messages are **not stored**: no database, no logs of message content.
- The free tier of the Gemini API may use requests to improve Google's products, so **avoid pasting personal details** like account numbers.
- It gives guidance, not a guarantee. When in doubt, contact the company through its official app or number.

## Limitations and next steps

- The test set is small and hand-written. Next: evaluate on a larger set of real (anonymised) scam messages.
- The brand list covers about 20 Indian and Kuwaiti brands. Next: expand it and let users report new scams.
- Screenshot upload (read a message from an image), a WhatsApp bot, and a domain-age check are planned.
- Fine-tuning a small model and comparing it with the rules + LLM approach.

## Built with

Built during ForgeHacks, December 20–27, 2026. AI coding assistants were used to help write code, as the hackathon rules allow. The project's own use of AI is the Gemini explanation layer described above.

## License

MIT
