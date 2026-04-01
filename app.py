from flask import Flask, render_template, request, jsonify
from credential_extractor import CredentialExtractor
from output_formatter import format_as_swift_init
import os

app = Flask(__name__)
extractor = CredentialExtractor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    try:
        file_bytes = file.read()
        filename = file.filename
        credentials = extractor.extract(filename, file_bytes)
        swift_code = format_as_swift_init(credentials)
        
        return jsonify({
            'filename': filename,
            'credentials': credentials,
            'swift_code': swift_code,
            'message': f"Successfully processed {filename}"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=8000)
