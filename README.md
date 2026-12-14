# 🗄️ LangChain: Chat with SQL DB

A Streamlit web application built with LangChain and Groq to chat with a local SQLite 3 database (`student.db`) or a MySQL database using natural language.

## Tech Stack & Libraries Used
- **Frontend:** Streamlit
- **LLM & Framework:** LangChain (`langchain-community`), Groq (`langchain-groq` using `openai/gpt-oss-120b`)
- **Database & ORM:** SQLite 3 (`sqlite3`), MySQL (`mysql-connector-python`), SQLAlchemy (`sqlalchemy`)

## Project Files
- `sqlite.py`: Creates the local `student.db` SQLite database, defines the `STUDENT` table (`NAME`, `CLASS`, `SECTION`, `MARKS`), and inserts student records.
- `app.py`: The main Streamlit application that connects to either `student.db` or a MySQL database and runs a LangChain SQL `tool-calling` agent with `StreamlitCallbackHandler`.
- `requirements.txt`: Lists the required Python dependencies.

## Setup & Usage

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create the local SQLite database (optional, if using SQLite):**
   ```bash
   python sqlite.py
   ```

3. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

4. **Configure in the app sidebar:**
   - Choose between **Use SQLLite 3 Database- Student.db** or **Connect to you MySQL Database** (enter Host, User, Password, and Database name).
   - Enter your **Groq API Key**.
   - Ask questions about your database in the chat input.
