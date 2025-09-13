import os
from flask import Flask, send_from_directory
from dotenv import load_dotenv

load_dotenv()

# 1. Import the Blueprints from your API files
from api.summarization_api import summarization_bp
from api.qa_document_api import qa_bp
from api.learning_path_api import learning_path_bp

# Initialize the Flask app
app = Flask(__name__)

# 2. Register each Blueprint with the Flask app
# This connects the routes defined in your API files to the main app
app.register_blueprint(summarization_bp)
app.register_blueprint(qa_bp)
app.register_blueprint(learning_path_bp)


# --- Static Page Serving (for the frontend) ---

@app.route('/')
def serve_home():
    return send_from_directory('public', 'index.html')

@app.route('/summarize')
def serve_summarize():
    return send_from_directory('public', 'summarize.html')

@app.route('/qa')
def serve_qa():
    return send_from_directory('public', 'qa.html')

@app.route('/learning-path')
def serve_learning_path():
    return send_from_directory('public', 'learning_path.html')


# --- Main Execution ---
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

