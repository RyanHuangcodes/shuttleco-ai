import anthropic
import streamlit as st
import yaml
from dotenv import load_dotenv

load_dotenv()  # This reads ANTHROPICS API key from .env

with open("orgs/shuttleco/config.yaml") as f:
    config = yaml.safe_load(f)

client = anthropic.Anthropic()  # Find API key automically from claude library

st.title(f"{config['name']} Assistant")

# Streamlit reruns this whole file on every message
# so chat history is kept in session_state
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# Code below saves every question and response to array
# the arrays plus new questions from user are all added
# to be send to the claude API so the context is saved
# and the loop above reruns the whole file on everynew
# message

# The chat gray texts says "Ask about..." untill user types something
if prompt := st.chat_input("Ask about products, orders, returns..."):
    # save and show the user's message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # send the system prompt + full history to Claude
    with st.chat_message("assistant"):
        response = client.messages.create(
            model=config["model"],
            max_tokens=1024,
            system=config["system_prompt"],
            messages=st.session_state.messages,
        )
        answer = response.content[0].text
        st.markdown(answer)

    # save Claude's reply so it's part of the history next time
    st.session_state.messages.append({"role": "assistant", "content": answer})
