import markdown
from xhtml2pdf import pisa
import sys 

def convert_md_to_pdf(md_file_path, pdf_file_path):
    # Read the markdown file
    with open(md_file_path, 'r', encoding='utf-8') as f:
        md_text = f.read()
    
    # Convert markdown to html using markdown library
    # Adding extension for fenced code blocks
    html_body = markdown.markdown(md_text, extensions=['fenced_code', 'tables'])
    
    # Create valid HTML wrapper
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Project Report</title>
        <style>
            @page {{
                size: A4;
                margin: 2cm;
            }}
            body {{
                font-family: Helvetica, Arial, sans-serif;
                font-size: 12pt;
                line-height: 1.5;
                color: #333;
            }}
            h1 {{ font-size: 20pt; color: #111; border-bottom: 1px solid #ccc; padding-bottom: 5px; }}
            h2 {{ font-size: 16pt; color: #222; margin-top: 1.5em; }}
            h3 {{ font-size: 14pt; color: #333; }}
            p {{ margin-bottom: 1em; text-align: justify; }}
            pre {{
                background-color: #f4f4f4;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-family: Courier, monospace;
                font-size: 10pt;
                white-space: pre-wrap;
            }}
            code {{
                font-family: Courier, monospace;
                background-color: #f4f4f4;
                padding: 2px 4px;
                font-size: 11pt;
            }}
            ul, ol {{ margin-bottom: 1em; }}
            li {{ margin-bottom: 0.5em; }}
        </style>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """
    
    # Convert HTML to PDF
    with open(pdf_file_path, "wb") as output_pdf:
        # pisa.CreatePDF returns a PISA document object. err is True if error occurred
        pisa_status = pisa.CreatePDF(html_content, dest=output_pdf)
    
    if pisa_status.err:
        print("Error during PDF generation")
        sys.exit(1)
    else:
        print(f"Successfully generated {pdf_file_path}")

if __name__ == "__main__":
    artifact_path = r"C:\Users\kamis\.gemini\antigravity\brain\03b76cfd-e2ed-4ff3-84a2-7b6c5032183e\report.md"
    pdf_out = "report.pdf"
    convert_md_to_pdf(artifact_path, pdf_out)
