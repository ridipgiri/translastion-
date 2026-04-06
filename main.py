import streamlit as st
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser

# 1. Setup the Streamlit Page
st.set_page_config(page_title="Hindi Support Bot", page_icon="🤖")
st.title("🤖 Hindi Customer Support")

# 2. Sidebar for API Key
api_key = st.sidebar.text_input("Enter your Groq API Key", type="password")

if api_key:
    os.environ["GROQ_API_KEY"] = api_key
    
    # 3. Initialize Model and Chain (Strictly Hindi)
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful customer support bot. Answer strictly in Hindi (Devanagari script) regardless of the language the user speaks. Keep answers concise."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}")
    ])
    
    chain = prompt | llm | StrOutputParser()

    # 4. Streamlit Session State for Memory
    # Streamlit re-runs the script on every input, so we MUST store memory in session_state
    if "store" not in st.session_state:
        st.session_state.store = {}
        
    def get_session_history(session_id: str) -> BaseChatMessageHistory:
        if session_id not in st.session_state.store:
            st.session_state.store[session_id] = InMemoryChatMessageHistory()
        return st.session_state.store[session_id]

    bot_with_memory = RunnableWithMessageHistory(
        chain,
        get_session_history,
        input_messages_key="question",
        history_messages_key="history",
    )

    # 5. Build the Chat Interface
    # Store UI messages in session state so they don't disappear
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display past chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 6. Chat Input & Streaming Logic
    if user_input := st.chat_input("आपकी क्या मदद कर सकता हूँ? (How can I help you?)"):
        
        # Display User Message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Generate and Stream Bot Response
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            config = {"configurable": {"session_id": "streamlit_user_123"}}
            
            full_response = ""
            
            # Stream the chunks directly to the Streamlit UI
            for chunk in bot_with_memory.stream({"question": user_input}, config=config):
                full_response += chunk
                response_placeholder.markdown(full_response + "▌") # Adds a blinking cursor effect
            
            # Finalize response without the cursor
            response_placeholder.markdown(full_response)
            
        # Save Bot Message to UI History
        st.session_state.messages.append({"role": "assistant", "content": full_response})

else:
    st.warning("👈 Please enter your Groq API Key in the sidebar to start chatting!")