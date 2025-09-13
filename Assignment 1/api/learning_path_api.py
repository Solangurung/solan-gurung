import os
from flask import Blueprint, request, jsonify
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# Load environment variables once from the .env file in the project root
load_dotenv()

# Create the Blueprint, a self-contained "mini-application"
learning_path_bp = Blueprint('learning_path_api', __name__)

# Initialize the LangChain components once when the server starts for efficiency
llm = ChatOpenAI(
    model="mistralai/mistral-7b-instruct:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    default_headers={"HTTP-Referer": "http://localhost"},
)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert curriculum planner. Create a detailed, step-by-step learning path for the user's topic."),
    ("user", "Topic: {topic}")
])
chain = prompt | llm | StrOutputParser()

# Define the API route using the Blueprint
# Note the trailing slash to match the frontend fetch call
@learning_path_bp.route('/api/learning-path/', methods=['POST'])
def learning_path_route():
    """Handles requests to generate a learning path for a given topic."""
    try:
        data = request.get_json()
        if not data or 'topic' not in data:
            return jsonify({"error": "Missing 'topic' in request body"}), 400

        topic = data['topic']
        
        # Use the pre-initialized chain to process the request
        path_string = chain.invoke({"topic": topic})
        
        # Split the single string response from the AI into a list for the frontend
        path_list = [step.strip() for step in path_string.split('\n') if step.strip()]
        
        return jsonify({"path": path_list})

    except Exception as e:
        # Catch any errors during the API call and log them to the terminal
        print(f"CRITICAL ERROR in /api/learning-path: {e}")
        return jsonify({"error": "An error occurred processing your request."}), 500

