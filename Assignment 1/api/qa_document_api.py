import os
import io
import pypdf
from flask import Blueprint, request, jsonify
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

# Load environment variables once from the .env file in the project root
load_dotenv()

# Create the Blueprint for the Q&A API
qa_bp = Blueprint('qa_api', __name__)

# Initialize the LangChain components once when the server starts for efficiency
llm = ChatOpenAI(
    model="mistralai/mistral-7b-instruct:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    default_headers={"HTTP-Referer": "http://localhost"},
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Answer the user's question based ONLY on the provided context. If the answer is not in the context, say 'I cannot answer this question based on the provided text.'"),
    ("user", "Context:\n\n{context}\n\nQuestion: {question}")
])

chain = prompt | llm | StrOutputParser()

def extract_text_from_pdf(file_stream):
    """Extracts text from a PDF file stream."""
    try:
        pdf_reader = pypdf.PdfReader(file_stream)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def extract_text_from_txt(file_stream):
    """Extracts text from a TXT file stream."""
    try:
        return file_stream.read().decode('utf-8')
    except Exception as e:
        print(f"Error reading TXT: {e}")
        return ""

# Define the API route using the Blueprint
@qa_bp.route('/api/qa/', methods=['POST'])
def qa_document_route():
    """Handles file upload and Q&A request."""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file part in the request"}), 400
        
        file = request.files['file']
        question = request.form.get('question', '')

        if file.filename == '':
            return jsonify({"error": "No file was selected"}), 400
        
        if not question:
            return jsonify({"error": "No question was provided"}), 400

        context = ""
        # Read the uploaded file into an in-memory stream to be processed
        file_stream = io.BytesIO(file.read())

        if file.filename.endswith('.pdf'):
            context = extract_text_from_pdf(file_stream)
        elif file.filename.endswith('.txt'):
            context = extract_text_from_txt(file_stream)
        else:
            return jsonify({"error": "Unsupported file type. Please upload a .pdf or .txt file."}), 400

        if not context.strip():
            return jsonify({"error": "Could not extract any text from the file. It might be empty or corrupted."}), 500

        # Use the pre-initialized chain to process the request
        answer = chain.invoke({"context": context, "question": question})
        
        # The frontend expects the JSON key to be 'answer'
        return jsonify({"answer": answer})

    except Exception as e:
        print(f"CRITICAL ERROR in /api/qa: {e}")
        return jsonify({"error": "An error occurred processing your request."}), 500

