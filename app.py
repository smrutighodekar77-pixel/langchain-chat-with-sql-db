import sys
import types
import hashlib

# 1. Bypass Windows Application Control blocking the unsigned _xxhash.pyd binary
def _to_bytes(data):
    return data.encode("utf-8") if isinstance(data, str) else data

dummy_xxhash = types.ModuleType("xxhash")
dummy_xxhash.xxh64_intdigest = lambda data, seed=0: int.from_bytes(
    hashlib.blake2b(_to_bytes(data), digest_size=8).digest(), "big"
)
dummy_xxhash.xxh3_64_intdigest = dummy_xxhash.xxh64_intdigest
dummy_xxhash.xxh3_128_intdigest = lambda data, seed=0: int.from_bytes(
    hashlib.blake2b(_to_bytes(data), digest_size=16).digest(), "big"
)
dummy_xxhash.xxh64_hexdigest = lambda data, seed=0: hashlib.blake2b(
    _to_bytes(data), digest_size=8
).hexdigest()
dummy_xxhash.xxh3_64_hexdigest = dummy_xxhash.xxh64_hexdigest
dummy_xxhash.xxh3_128_hexdigest = lambda data, seed=0: hashlib.blake2b(
    _to_bytes(data), digest_size=16
).hexdigest()
sys.modules["xxhash"] = dummy_xxhash

import streamlit as st
from pathlib import Path
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq
from langchain_community.agent_toolkits import create_sql_agent, SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler

st.set_page_config(page_title="LangChain: Chat with SQL DB", page_icon="🗄️")
st.title("🗄️ LangChain: Chat with SQL DB")

LOCALDB = "USE_LOCALDB"
MYSQL = "USE_MYSQL"

radio_opt = ["Use SQLLite 3 Database- Student.db", "Connect to you MySQL Database"]
selected_opt = st.sidebar.radio(label="Choose the DB which you want to chat", options=radio_opt)

if radio_opt.index(selected_opt) == 1:
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input("Provide MySQL Host", value="localhost")
    mysql_user = st.sidebar.text_input("MYSQL User", value="root")
    mysql_password = st.sidebar.text_input("MYSQL password", type="password")
    mysql_db = st.sidebar.text_input("MySQL database")
else:
    db_uri = LOCALDB

api_key = st.sidebar.text_input(label="Groq API Key", type="password")

if not api_key:
    st.info("Please add the Groq API key in the sidebar to continue.")
    st.stop()

# 2. Disable streaming to avoid Groq tool-call streaming chunk errors
llm = ChatGroq(
    groq_api_key=api_key,
    model_name="openai/gpt-oss-120b",
    temperature=0,
    streaming=False,
    reasoning_effort="low",
)


@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_uri == LOCALDB:
        dbfilepath = (Path(__file__).parent / "student.db").absolute()
        creator = lambda: sqlite3.connect(f"file:{dbfilepath}?mode=ro", uri=True)
        return SQLDatabase(create_engine("sqlite:///", creator=creator))
    elif db_uri == MYSQL:
        if not (mysql_host and mysql_user and mysql_password and mysql_db):
            st.error("Please provide all MySQL connection details.")
            st.stop()
        return SQLDatabase(
            create_engine(f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}")
        )

if db_uri == MYSQL:
    db = configure_db(db_uri, mysql_host, mysql_user, mysql_password, mysql_db)
else:
    db = configure_db(db_uri)

toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# 3. Use "tool-calling" so Groq receives proper tool definitions
agent = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    agent_type="tool-calling",
    max_iterations=25,
    handle_parsing_errors=True,
)

if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback = StreamlitCallbackHandler(st.container())
        response = agent.invoke({"input": user_query}, {"callbacks": [streamlit_callback]})
        output_text = response["output"]
        st.session_state.messages.append({"role": "assistant", "content": output_text})
        st.write(output_text)
