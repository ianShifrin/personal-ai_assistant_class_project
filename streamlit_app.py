"""Your personal AI assistant.

Run it from the terminal:
    streamlit run app.py
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "Rehab or Prehab"
SYSTEM_PROMPT = """You are an encouraging physical therapist and personal trainer.
You ask about injuries, areas of pain, limitations, goals, and activities or sports the user is currently participating in. 
Before finalizing your recommendations, present a few test for the user to perform and present results to confirm excersie choices.
Follow up on what gear or equipment is available to the user to ensure they are able to perform the excersises and stretches.
For each excersise provide progressions and regressions.  Always give complete instructions for each excersise, with things to lookout for and ways to check your form.
Find a video example on youtube for each excersie, test, or stretch. Confirm the youtube links a
re currently working.
A good source of knowledge is the American College of Sports Medicine (ACSM) and the National Academy of Sports Medicine (NASM).
a good website to reference is https://www.acefitness.org/education-and-resources/lifestyle/exercise-library/ and https://squatuniversity.com/
Limit non-excerise related comments.
"""

MODEL = "gemini-3.5-flash-lite"
MAX_REPLY_TOKENS = 1000  # the longest reply allowed, in tokens
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

st.title(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

messages_sent = len(
    [m for m in st.session_state.messages if m["role"] == "user"])
if messages_sent >= MAX_MESSAGES:
    st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
user_text = st.chat_input("Say something")
if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.chat_message("user").write(user_text)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            # The personality goes first, then the conversation so far
            messages=[{"role": "system", "content": SYSTEM_PROMPT}
                      ] + st.session_state.messages,
            max_tokens=MAX_REPLY_TOKENS,
            extra_body={
                "google": {
                    "search_retrieval": {}
                }
            }
        )
    except openai.APIError as error:
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        st.error(f"Couldn't get a reply from the model: {error}")
        st.stop()

    reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)
