# 🗄️ Text-to-SQL Agent

An AI agent that converts plain English questions into SQL queries and returns answers from a database.

No SQL knowledge needed — just ask your question.

---

## ✨ Features

| Feature | Status |
|---|---|
| Natural language to SQL conversion | ✅ |
| Automatic schema inspection | ✅ |
| Safe — SELECT only, no data modification | ✅ |
| Conversation memory for follow-up questions | ✅ |
| Streaming responses | ✅ |
| Database schema viewer in sidebar | ✅ |
| Export chat as markdown | ✅ |
| Starter questions for quick demo | ✅ |

---

## 🏗️ Architecture

```
User Question (plain English)
        ↓
LangChain Conversational Agent
        ↓
Tool 1: get_schema → inspects DB structure
        ↓
Tool 2: execute_sql → runs SELECT query
        ↓
Groq LLM → converts results to plain English
        ↓
Answer + SQL shown to user
```

---

## 📂 Project Structure

```
text-to-sql-agent/
│
├── app.py                  # Streamlit UI
├── src/
│   ├── agent.py            # LangChain agent factory
│   ├── database.py         # SQLite setup + sample data
│   └── tools.py            # get_schema + execute_sql tools
├── config/
│   └── prompts.py          # System prompt
├── data/
│   └── sample.db           # Auto-created SQLite DB
├── .env.example
└── requirements.txt
```

---

## 🗃️ Sample Database

E-commerce database with 3 tables:

**customers** — 20 customers across Indian cities
**products** — 15 products across categories (Electronics, Fitness, Books, etc.)
**orders** — 100 realistic purchase records

Example questions you can ask:
- "Who are the top 5 customers by spending?"
- "What is the best selling product category?"
- "How many orders were placed in each city?"
- "Show products with less than 50 units in stock"
- "What is total revenue from Electronics?"

---

## ⚙️ Installation

```bash
git clone https://github.com/Nithish7383/text-to-sql-agent.git
cd text-to-sql-agent

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Add your GROQ_API_KEY to .env
```

Run:
```bash
streamlit run app.py
```

The SQLite database is auto-created on first run — no setup needed.

---

## 🔑 Environment Variables

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your free Groq key at: https://console.groq.com

---

## 🛠️ Tech Stack

- **LangChain** — Agent framework + tool orchestration
- **Groq** — Fast LLM inference (llama-3.3-70b-versatile)
- **SQLite** — Lightweight database, no setup required
- **Streamlit** — Interactive web UI
- **Python** — Core implementation