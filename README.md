# Interview AI Chatbot

An AI-powered interview preparation assistant built with Streamlit and the Perplexity API. This chatbot simulates realistic interview scenarios by acting as a hiring manager, asking relevant questions based on your CV and the target job description, and providing constructive feedback to help you improve your interview performance.

## Features

- **Interactive Interview Simulation**: Conversational AI that asks both generic and job-specific interview questions
- **Document Upload Support**: Upload your CV and job descriptions in PDF, TXT, DOC, or DOCX formats
- **Personalized Questions**: Tailored interview questions based on your CV and the job description
- **Streaming Responses**: Real-time AI responses for a natural conversation flow
- **Constructive Feedback**: Receive detailed feedback and improvement suggestions after completing the interview

## Project Structure

```
.
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker configuration for containerization
└── .streamlit/
    └── secrets.toml    # API keys and secrets (not tracked in git)
```

## Setup & Installation

### Prerequisites

- Python 3.11 or higher
- Docker (optional, for containerized deployment)
- Perplexity API key (or any OpenAI-compatible API key)

### Local Setup

1. **Clone the repository**:
   ```bash
   git clone <your-repository-url>
   cd <repository-name>
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API credentials**:
   
   Create a `.streamlit` folder in the project root and add a `secrets.toml` file:
   ```bash
   mkdir .streamlit
   ```
   
   Create `.streamlit/secrets.toml` with the following content:
   ```toml
   [api_keys]
   PERPLEXITY_API_KEY = "your-actual-api-key-here"
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

The application will be available at `http://localhost:8501`.

## Docker Deployment

### Building the Docker Image

```bash
docker build -t interview-ai-chatbot .
```

### Running the Docker Container

```bash
docker run -p 8501:8501 interview-ai-chatbot
```

The application will be accessible at `http://localhost:8501`.

**Note**: Make sure your `.streamlit/secrets.toml` file is present before building the Docker image, as it gets copied into the container during the build process.

## Using Alternative API Providers

While this project is configured to use the Perplexity API, you can easily switch to any OpenAI-compatible API provider:

1. Update the API key in `.streamlit/secrets.toml`:
   ```toml
   [api_keys]
   YOUR_API_KEY_NAME = "your-api-key"
   ```

2. Modify the `get_client()` function in `app.py`:
   ```python
   @st.cache_resource
   def get_client():
       api_key = st.secrets["api_keys"]["YOUR_API_KEY_NAME"]
       client = OpenAI(api_key=api_key, base_url="https://your-api-provider-url.com")
       return client
   ```

## How to Use

1. **Start the application** using either method described above
2. **Upload your CV** and the **job description** when prompted
3. **Type "Hello"** to begin the interview simulation
4. **Answer the questions** naturally as you would in a real interview
5. **Type "End interview"** when you're ready to receive feedback
6. **Review the feedback** and suggestions for improvement
