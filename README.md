# Multi-Agent Social Media Content Creator

This project is a multi-agent AI system built using LangChain and LangGraph. It takes a user's topic and social media platform selections to generate comprehensive, properly-formatted, and high-quality social media content through the collaboration of four specialized AI agents. 

## Architecture

The system utilizes a LangGraph workflow with a shared state and conditional routing. The agents (nodes) include:
1. **Strategy Agent**: Analyzes the topic, identifies the target audience, tone, and strategic angles.
2. **Content Writer Agent**: Drafts customized text for each selected platform (Twitter/X, Instagram, LinkedIn, Facebook) following specific platform rules.
3. **Hashtag & SEO Agent**: Generates optimized hashtags and keywords for each platform draft.
4. **Quality Reviewer Agent**: Evaluates the drafted content for tone, formatting, and quality. 
   - **Quality Control Loop:** If the reviewer finds issues, it rejects the content, provides feedback, and routes the draft back to the Content Writer for a revision.
   - If approved (or if the max revision attempts are met), it compiles the final polished content into a formatted Markdown output.

The application uses the Groq API (Llama 3.1) for fast inference and Streamlit for an interactive, graphical user interface.

## Local Setup and Installation

Follow these steps to run the project locally.

### 1. Clone the Repository
Clone this repository to your local machine:
```bash
git clone <your-repository-url>
cd RecipeGen
```

### 2. Create a Virtual Environment
It is recommended to use a virtual environment to manage dependencies:

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install the required packages using pip:
```bash
pip install langchain langgraph langchain-groq streamlit
```

### 4. Run the Application
Start the Streamlit graphical interface:
```bash
streamlit run multi_agent_system.py
```

This command will automatically open a local server in your default web browser where you can interact with the AI agents. 

### 5. Add Your Groq API Key
This project requires a free Groq API key for inference. You can get one at [console.groq.com](https://console.groq.com/keys). 
Once the Streamlit interface is open, simply securely insert your API key into the sidebar configuration panel to start generating content!
