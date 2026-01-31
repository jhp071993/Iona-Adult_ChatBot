# Iona — Conversational AI experiments & tools 🧠💬

[![tests](https://github.com/jhp071993/Iona-Adult_ChatBot/actions/workflows/python-package.yml/badge.svg)](https://github.com/jhp071993/Iona-Adult_ChatBot/actions/workflows/python-package.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Iona is a small collection of Python-based conversational agents and experimentation tooling. This repo contains:
- pattern-based chatbots (e.g., **Smart Iona**) designed for fast, deterministic replies,
- fine-tuned transformer artifacts and training helpers (see `iona_superior/`),
- datasets and small production/test scripts to run or evaluate the bots.

> This project is meant for experimentation, learning, and lightweight deployments — not a production-grade conversational platform.

---

## ✨ Key features

- **Smart Iona**: pattern and example-driven chatbot with a simple memory system (`smart_iona_memory.json`).
- **Superior Iona**: artifacts and checkpoints for transformer-based experiments in `iona_superior/`.
- Built-in datasets and dataset generators in `enhanced_iona_bot/datasets/`.
- Training helpers using `transformers`, `datasets`, `torch`, and `accelerate`.
- Small production wrappers and tests in `production/` and `tests/`.

---

## 🔧 Requirements

- Python 3.8+ recommended
- See `requirements.txt` / `setup.py` for exact dependency versions (this project uses `transformers`, `datasets`, `torch`, and `accelerate`).

Install dependencies:

```powershell
# create and activate a virtual environment (Windows example)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# or install the package in editable mode
pip install -e .
```

---

## 🚀 Quick start

1. Start with a virtual environment and install dependencies (see the top of the file):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# or install the package in editable mode for the `iona-bot` console script
pip install -e .
```

2. Run the pattern-based demo (Smart Iona):

```powershell
python enhanced_iona_bot/smart_iona_bot.py
```

Example (what you should expect):

```text
💬 Human: What's your name?
💋 Iona: Hey gorgeous! I'm Iona. How's your day going?
```

3. Run the production wrapper (if you need a simple packaged entrypoint):

```powershell
python production/smart_iona_bot.py
# or, after `pip install -e .`:
iona-bot
```

4. Use the bot programmatically (embedding example):

```python
from enhanced_iona_bot.smart_iona_bot import SmartIonaBot
bot = SmartIonaBot()
print(bot.generate_response('Hi there!'))
```

5. Run the tests:

```powershell
python -m pytest -q
```

### Troubleshooting tips

- FileNotFoundError for `conversational_sexy_data.json`: run the script from the repository root or generate datasets with `enhanced_iona_bot/datasets/create_conversational_sexy_data.py`.
- If interactive demo prints odd paths or fails to find files on Windows, confirm current directory is the repo root when launching the script.
- For transformer training, ensure `torch` is installed with CUDA support if you plan to train on GPU.
- Want less verbose output? Use the `SmartIonaBot` API and integrate it into your own runner to control logging and UX.


---

## 🧪 Training & data

- Training scripts and model artifacts live in `iona_superior/` and related notebooks/scripts.
- Dataset sources and converters are in `enhanced_iona_bot/datasets/` and `data/`.

Training requires the packages listed in `requirements.txt` and a GPU for practical fine-tuning speeds.

---

## 💾 Files the project creates

- `smart_iona_memory.json`, `superior_iona_memory.json` — simple JSON memory files
- Model checkpoints in `iona_superior/` when training/fine-tuning
- Conversation logs when running interactive sessions

---

## 🛠️ Customization

- Edit dataset files in `enhanced_iona_bot/datasets/` to add or change conversational examples.
- Use `enhanced_iona_bot.create_conversational_sexy_data.py` to prepare or regenerate datasets.
- Tweak memory behavior in `enhanced_iona_bot/smart_iona_bot.py` for different persistence strategies.

---

## Contributing

Contributions are welcome — open an issue or submit a PR. Keep changes focused and include tests when appropriate.

---

## License & contact

This repository is *experimental* and intended for educational use. For questions or suggestions, open an issue or contact the repository owner.


---

Happy hacking! 🧩