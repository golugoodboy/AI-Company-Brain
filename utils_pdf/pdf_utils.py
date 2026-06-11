from pypdf import PdfReader

#pdf reader
def read_pdf(filepath):
    with open(filepath, "rb", encoding = "utf-8") as file:
        pdf = PdfReader(file)
        text = ""
        for page in pdf.pages:
            text += page.extract_text() + "\n"
        return text