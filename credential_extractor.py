import re
import PyPDF2
from docx import Document
import io

class CredentialExtractor:
    def __init__(self):
        # Common credential patterns
        self.patterns = {
            'Client ID': r'(?i)Client[_-]?ID[:= ]\s*([a-zA-Z0-9_-]+)',
            'Channel ID': r'(?i)Channel[_-]?ID[:= ]\s*([a-zA-Z0-9_-]+)',
            'Application Name': r'(?i)Application[_-]?name[:= ]\s*([a-zA-Z0-9\s_-]+?)(?=\s\d|$)',
            'Package Name': r'(?i)Package[_-]?name[:= ]\s*([a-zA-Z0-9\.-]+)',
            'Password': r'(?i)(?:password|passwd|pwd|secret)[:= ]\s*([a-f0-9]{32}|[^\s]{6,})',
            'License Key': r'(?i)(?:license[_-]?key|license)[:= ]\s*([a-zA-Z0-9\-]{16,})',
            'Activation Key': r'(?i)(?:activation[_-]?key|activation)[:= ]\s*([a-zA-Z0-9@_]{8,})',
            'Feature File Path': r'(?i)Feature[_-]?file[_-]?Path[:= ]\s*([^\s]+)',
            'API Key': r'(?i)(?:api[_-]?key|apikey|secret|access[_-]?token|token)[:= ]\s*([a-zA-Z0-9_\-\.]{16,})',
            'Username': r'(?i)(?:username|user|login|email)[:= ]\s*([^\s]+@[^\s]+\.[^\s]+|[a-zA-Z0-9_\-\.]{3,})',
            'Generic Credential': r'(?i)(?:cred|credential|key(?![_-]?code))[:= ]\s*([^\s]{8,})',
            'AWS Key': r'AKIA[0-9A-Z]{16}',
            'AWS Secret': r'(?i)aws[_-]?secret[_-]?access[_-]?key[:= ]\s*([a-zA-Z0-9/+=]{40})'
        }

    def extract_from_text(self, text):
        results = []
        # Normalize text: replace multiple spaces/newlines with single space
        normalized_text = re.sub(r'\s+', ' ', text)
        
        # Define the fields to look for based on user requirements
        fields = {
            'Client ID': r'Client ID (\d+)',
            'Channel ID': r'Channel ID (\d+)',
            'Application Name': r'Application name (.*?) \d+ Package name',
            'Package Name': r'Package name (.*?) \d+ Password',
            'Password': r'Password ([a-f0-9]{32})',
            'License Key': r'License key ([a-f0-9-]{36})',
            'Activation Key': r'Activation key (.*?) \d+ Commit Code ID',
            'Feature File Path': r'Feature file Path (.*?) \d+ Integration document'
        }

        for label, pattern in fields.items():
            match = re.search(pattern, normalized_text)
            if match:
                value = match.group(1).strip()
                results.append({
                    'type': label,
                    'value': value,
                    'context': normalized_text[max(0, match.start()-20):min(len(normalized_text), match.end()+20)]
                })

        # Add generic patterns for other documents
        generic_patterns = {
            'API Key': r'(?i)(?:api[_-]?key|apikey|secret|access[_-]?token|token)[:= ]\s*([a-zA-Z0-9_\-\.]{16,})',
            'AWS Key': r'AKIA[0-9A-Z]{16}'
        }

        for label, pattern in generic_patterns.items():
            matches = re.finditer(pattern, normalized_text)
            for match in matches:
                value = match.group(1).strip() if match.groups() else match.group(0).strip()
                if not any(r['value'] == value for r in results):
                    results.append({
                        'type': label,
                        'value': value,
                        'context': normalized_text[max(0, match.start()-20):min(len(normalized_text), match.end()+20)]
                    })

        return results

    def extract_from_pdf(self, file_bytes):
        text = ""
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return self.extract_from_text(text)

    def extract_from_docx(self, file_bytes):
        text = ""
        doc = Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            text += para.text + "\n"
        return self.extract_from_text(text)

    def extract(self, filename, file_bytes):
        if filename.endswith('.pdf'):
            return self.extract_from_pdf(file_bytes)
        elif filename.endswith('.docx'):
            return self.extract_from_docx(file_bytes)
        else:
            # Treat as plain text
            return self.extract_from_text(file_bytes.decode('utf-8', errors='ignore'))
