import streamlit as st
from openai import OpenAI
from perplexity import Perplexity
import os

@st.cache_resource
def get_client():
    api_key = st.secrets["api_keys"]["PERPLEXITY_API_KEY"]
    client = OpenAI(api_key = api_key, base_url="https://api.perplexity.ai")
    #client = Perplexity(api_key=api_key)
    return client

def extract_text_from_file(uploaded_file):
    """Extract text from uploaded files: pdf, plain text, and ms word documents"""
    try:
        if uploaded_file.type == "application/pdf":
            return extract_pdf_text(uploaded_file)
        
        elif uploaded_file.type == "text/plain":
            return str(uploaded_file.read(), "utf-8")
        
        elif uploaded_file.type in ["application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
            import docx
            doc = docx.Document(uploaded_file)
            text_content = ""
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            return text_content
        
        else:
            return f"File type {uploaded_file.type} is not supported for text extraction."
    
    except Exception as e:
        return f"Error extracting text from file: {str(e)}"

def extract_pdf_text(uploaded_file):
    """Extract text from PDF using multiple methods in case one doesn't work"""
    text_content = ""
    
    # Method 1: pdfplumber
    try:
        import pdfplumber
        
        # Put file pointer at 0
        uploaded_file.seek(0)
        
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n"
        
        return text_content
    
    except Exception as e:
        st.warning(f"pdfplumber extraction failed: {str(e)}")
    
    # Method 2: Try pypdf in case the other one doesn't work
    try:
        from pypdf import PdfReader
        
        # Put file pointer at 0
        uploaded_file.seek(0)
        
        pdf_reader = PdfReader(uploaded_file)
        for page in pdf_reader.pages:
            text_content += page.extract_text()
        
        return text_content
    
    except Exception as e:
        st.warning(f"pypdf extraction failed: {str(e)}")
    
    # If all methods fail
    return "Failed to extract readable text from this PDF using all available methods (pdfplumber, pypdf)."

# page title
st.set_page_config(
    page_title="Interview Prep AI Chatbot",
    layout="centered",
)

SYSTEM_PROMPT = """
Act as a hiring manager who helps prepare the users for real life interviews.

You will start by greeting the user and asking them for two sources of information: their CV and the job description. 

Once the user has provided the necessary information, very briefly inform the user that they can start the interview interaction whenever they are ready by typing “Hello”, and they can end it by typing “End interview”. 

During the interview interaction make sure to ask both common generic interview questions (like “Why are you applying for this position?”) and job-specific questions, based on the description and the CV. 

Ask a maximum of 10 questions and not all at once, and when this limit is reached you can end the interview and provide constructive feedback. 

Make this interaction conversational, meaning ask a question, wait for an answer, ask another question again and repeat until the end of the interview. Reserve any feedback for the end. 

When the user types “End interview”, stop the questioning and provide constructive feedback, tips on how to improve the given answers, and give examples of improved answers.
"""

st.title("Interview AI")

client = get_client()

# Memory
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hi, could you help me prepare for an interview?"},
        {"role": "assistant", 
         "content": f"""Hello! I'm glad you're here. As your hiring manager, I'd like to help you prepare for a real-life interview. \
         To get started, could you please share your CV and the job description you're targeting? This will allow me to tailor the \
         practice interview to your specific role """}
    ]

# Display chat history after each run
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input with file upload support
if prompt := st.chat_input("Type your message here...", accept_file=True, file_type=["pdf", "txt", "doc", "docx"]):

    user_text = prompt.get("text", "")
    uploaded_files = prompt.get("files", [])
    
    combined_content = user_text
    
    # Process uploaded files and add their content to the combined content
    if uploaded_files:
        for uploaded_file in uploaded_files:
            st.info(f"Processing file: {uploaded_file.name}")
            
            file_content = extract_text_from_file(uploaded_file)
            
            combined_content += f"\n\n--- Content from {uploaded_file.name} ---\n"
            combined_content += file_content
            
            with st.chat_message("user"):
                st.markdown(f"📎 **Uploaded:** {uploaded_file.name} ({uploaded_file.size} bytes)")
    
    
    if combined_content.strip():
        # Adding the combined message to chat history
        st.session_state.messages.append(
            {"role": "user", "content": combined_content}
        )
        
        # displaying user message
        with st.chat_message("user"):
            st.markdown(user_text if user_text else "File uploaded")
        
        api_messages = st.session_state.messages
        
        # getting a streaming response from the API
        with st.chat_message("assistant"):
            # a placeholder for the stream
            placeholder = st.empty()
            full_response = ""
            
            try:
                stream = client.chat.completions.create(
                    model="sonar",
                    messages=api_messages,
                    stream=True,
                )
                
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        # pulsating cursor
                        placeholder.markdown(full_response + "▌")
                
                placeholder.markdown(full_response)
                
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)
                full_response = "I apologize, but I encountered an error while processing your request. Please try again."
        
        # adding assistant response to chat history which will be re-displayed on the next run
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response}
        )
