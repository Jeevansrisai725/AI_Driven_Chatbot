import streamlit as st
import requests

# Page configuration
st.set_page_config(
    page_title="Health Awareness Chatbot",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

# API settings
API_URL = "http://localhost:8000"

def get_chat_response(message):
    """Get response from the backend API"""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": message}
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error communicating with the backend: {str(e)}")
        return None

def on_input_change():
    """Handle chat input changes."""
    user_input = st.session_state.user_input
    if user_input:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Get bot response
        response = get_chat_response(user_input)
        if response:
            # Add bot response to chat history
            st.session_state.messages.append({
                "role": "assistant",
                "content": response.get("response", "Sorry, I couldn't process that request."),
                "confidence": response.get("confidence", 0.0),
                "sources": response.get("sources", [])
            })

# Sidebar with information and emergency contacts
with st.sidebar:
    st.title("🏥 Health Awareness Chatbot")
    
    st.markdown("""
    ### About
    This chatbot provides information about:
    - Disease awareness
    - Health tips
    - Symptom checking
    - Prevention measures
    - Emergency guidance
    
    ### How to use
    Simply type your health-related question in the chat input below and press Enter.
    
    ### Disclaimer
    This chatbot provides general information only and should not be used as a substitute for professional medical advice.
    """)
    
    st.markdown("### Emergency Contacts")
    st.markdown("""
    - Emergency Services: 112
    - National Health Helpline: 1800-180-1104
    - COVID-19 Helpline: 1075
    """)

# Main chat interface
st.title("Chat with Health Assistant 👨‍⚕️")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            if "confidence" in message and message["confidence"] > 0:
                st.caption(f"Confidence: {message['confidence']:.2%}")
            if "sources" in message and message["sources"]:
                st.caption("Sources: " + ", ".join(message["sources"]))

# Chat input
st.chat_input(
    placeholder="Ask me about any health-related questions...", 
    key="user_input", 
    on_submit=on_input_change
)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Created for Smart India Hackathon 2025 | Health Awareness Initiative</p>
</div>
""", unsafe_allow_html=True)