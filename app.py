import streamlit as st
import yaml

from core.assistant import answer

with open("orgs/shuttleco/config.yaml") as f:
    config = yaml.safe_load(f)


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

# Update, the code is changed now that the brain is in place but now it
# simply asks the brain to send everything to claude instead of doing it here

# The chat gray texts says "Ask about..." untill user types something
if prompt := st.chat_input("Ask about products, orders, returns..."):
    # save and show the user's message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # send the system prompt + full history to Claude
    # ask the assistant's brain (core/assistant.py): it searches the docs (RAG),
    # then sends the prompt + found sections + history to Claude
    with st.chat_message("assistant"):
        # [:-1] = all messages except the one just added on line 33,
        # because answer() adds the new message itself
        reply, chunks = answer(prompt, st.session_state.messages[:-1], config)
        st.markdown(reply)

        # show which document sections the search found (lower distance = closer match)
        with st.expander("Sources used"):
            for c in chunks:
                st.markdown(
                    f"- **{c['source']}**: {c['section']} (distance {c['distance']:.2f})"
                )

    # save Claude's reply so it's part of the history next time
    st.session_state.messages.append({"role": "assistant", "content": reply})
