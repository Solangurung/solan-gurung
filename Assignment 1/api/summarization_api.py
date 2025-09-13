import os
from flask import Blueprint, request, jsonify
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# Load environment variables from the project's .env file
load_dotenv()

# 1. Create a Blueprint for summarization
# The first argument is the blueprint's name, the second is the import name.
summarization_bp = Blueprint('summarization_api', __name__)

# 2. Initialize LangChain components once when the module is loaded
llm = ChatOpenAI(
    model="mistralai/mistral-7b-instruct:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    default_headers={"HTTP-Referer": "http://localhost"},
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert text summarizer. Provide a concise, clear summary of the following text."),
    ("user", "{text}")
])

output_parser = StrOutputParser()
chain = prompt | llm | output_parser

# 3. Define the route using the Blueprint
@summarization_bp.route('/api/summarize', methods=['POST'])
def summarize_text_route():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' in request body"}), 400

        text = data['text']
        summary = chain.invoke({"text": text})
        
        return jsonify({"summary": summary})

    except Exception as e:
        print(f"Error in /api/summarize: {e}")
        return jsonify({"error": "An error occurred processing your request."}), 500

