# 🔥 Savage Bot

> A brutally honest, no-filter AI chatbot built on **Gemma 3** via **Ollama** with a sleek **WhatsApp-style** chat UI powered by **Streamlit**.  
> Responds in **Roman Urdu**. No sugar-coating. No apologies.

![Preview](assets/preview.png)

---

## 📌 What is this?

Savage Bot is a locally-running AI chatbot with a custom personality baked in via an Ollama `Modelfile`. It uses Google's **Gemma 3** as the base model and gives it a savage, unfiltered Roman Urdu personality through a system prompt.

No API keys. No cloud. Runs 100% on your machine.

---

## 🧠 How it works

```
Gemma 3 (base model)
      +
Ollama Modelfile (system prompt → savage personality)
      +
Streamlit (WhatsApp-style chat UI)
      =
Savage Bot 🔥
```

> **Note:** This is not gradient-based fine-tuning. The personality is injected via Ollama's `SYSTEM` prompt in the Modelfile — which means anyone can set it up in minutes without a GPU.

---

## 🗂️ Project Structure

```
savage-bot/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── modelfile/
│   └── Modelfile          ← personality lives here
│
├── app/
│   └── savage_chat.py     ← Streamlit UI
│
└── assets/
    └── preview.png        ← screenshot / demo gif
```

---

## ⚙️ Setup — Step by Step

### 1. Install Ollama

Download and install Ollama for your OS from [ollama.com](https://ollama.com)

Verify it works:
```bash
ollama --version
```

---

### 2. Pull the base model

```bash
ollama pull gemma3
```

This downloads Gemma 3 locally (~5GB). Grab a chai ☕ while it downloads.

---

### 3. Create the Savage model

```bash
ollama create savage-gemma -f modelfile/Modelfile
```

This applies the savage personality on top of Gemma 3. You can verify it was created:
```bash
ollama list
```

---

### 4. Install Python dependencies

Make sure you have Python 3.9+ installed, then:

```bash
pip install -r requirements.txt
```

---

### 5. Run the app

```bash
streamlit run app/savage_chat.py
```

Open your browser at `http://localhost:8501` and start chatting 🔥

---

## 🎨 Customizing the Personality

The entire personality is controlled by the `Modelfile`. Open `modelfile/Modelfile` and edit the `SYSTEM` block:

```
FROM gemma3

SYSTEM """
Tu ek savage AI hai. Seedha baat kar, koi filter nahi, koi meethi baatein nahi.
Hamesha Roman Urdu mein jawab de.
"""
```

Some ideas:
- Change the language — swap Roman Urdu for English, Punjabi, or anything else
- Make it more formal or more chaotic
- Give it a name and backstory
- Add topics it should never talk about

After editing the Modelfile, recreate the model:
```bash
ollama create savage-gemma -f modelfile/Modelfile
```

---

## 🖥️ Changing the Model Name

If you rename your model to something other than `savage-gemma`, update this line in `app/savage_chat.py`:

```python
# Line ~435 — change "savage-gemma" to your model name
model="savage-gemma",
```

---

## 📋 Requirements

| Tool | Version |
|------|---------|
| Python | 3.9+ |
| Ollama | Latest |
| Streamlit | Latest |
| RAM | 8GB minimum (16GB recommended) |

---

## 🐛 Common Issues

**`ollama: command not found`**  
→ Ollama isn't installed or not in your PATH. Re-install from [ollama.com](https://ollama.com)

**`Error: model savage-gemma not found`**  
→ You skipped Step 3. Run `ollama create savage-gemma -f modelfile/Modelfile`

**UI loads but nothing happens when I send a message**  
→ Make sure Ollama is running in the background. Start it with `ollama serve`

**Very slow responses**  
→ Normal on CPU-only machines. Gemma 3 runs faster with a GPU. You can try a smaller model like `gemma3:2b` instead.

---

## 🤝 Contributing

Pull requests are welcome! Some ideas if you want to contribute:
- Add support for different model backends
- Add voice input/output
- Add conversation export
- Improve the UI

---

## 📄 License

MIT License — do whatever you want with it.

---

## 👨‍💻 Author

Built by **Zeeshan** — CS student at FAST-NUCES Islamabad  
If you liked this project, drop a ⭐ on the repo!
