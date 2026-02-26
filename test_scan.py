import requests
import fitz  # PyMuPDF
import io

# 1. Create a mock PDF in memory
pdf = fitz.open()
page = pdf.new_page()

# Add standard professional resume text
text = """
JANE DOE
janedoe@gmail.com
Senior Software Engineer

EXPERIENCE
TechCorp Inc. — Senior Backend Engineer
2020 - Present
- Architected a highly scalable microservices platform using Python, handling 10k requests/sec.
- Mentored 5 junior engineers and led the migration of monolithic DB to PostgreSQL.
- Reduced latency by 40%.

EDUCATION
State University — B.S. in Computer Science
2015 - 2019

SKILLS
Python, Java, PostgreSQL, Redis, Kubernetes, AWS, System Architecture
"""
page.insert_text((50, 50), text, fontsize=11)
pdf_bytes = pdf.write()
pdf.close()

# 2. Send the PDF to the local /scan endpoint
url = "http://127.0.0.1:5000/scan"
files = {'resume': ('resume.pdf', pdf_bytes, 'application/pdf')}
print("Sending test resume to /scan endpoint...")

try:
    response = requests.post(url, files=files)
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    import json
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Connection error: {e}")
    print("Is the Flask app running on port 5000?")
