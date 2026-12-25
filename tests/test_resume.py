import io

import pytest
from docx import Document
from pypdf import PdfWriter

from app.models import MAX_RESUME_CHARS
from app.resume import MAX_FILE_BYTES, ResumeError, extract_resume, remove_contacts


def make_pdf(text: str) -> bytes:
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>"),
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    xref = len(out)
    out += b"xref\n0 6\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer << /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % xref


def make_docx() -> bytes:
    doc = Document()
    doc.add_paragraph("AI Engineering student")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Skills"
    table.cell(0, 1).text = "Python, PyTorch"
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def test_reads_pdf():
    assert "Built a recommender" in extract_resume("cv.PDF", make_pdf("Built a recommender")).text


def test_reads_docx_with_tables():
    text = extract_resume("cv.docx", make_docx()).text
    assert "AI Engineering student" in text
    assert "Skills | Python, PyTorch" in text


def test_reads_utf8_text():
    assert extract_resume("cv.txt", "Студент, Uczelnia Łódź".encode()).text == "Студент, Uczelnia Łódź"


def test_long_text_is_cut_and_reported():
    result = extract_resume("cv.txt", b"word " * MAX_RESUME_CHARS)
    assert result.truncated and len(result.text) == MAX_RESUME_CHARS


def test_contacts_are_removed_but_dates_stay():
    text = remove_contacts("a.b@mail.com +48 600 700 800 https://x.io/me github.com/me 2019 - 2023, 10 000 000 users")
    assert text == "[email] [phone] [link] [link] 2019 - 2023, 10 000 000 users"


def locked_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(100, 100)
    writer.encrypt("secret", algorithm="RC4-128")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize(
    ("name", "data", "message"),
    [
        ("cv.exe", b"MZ", "Upload a PDF"),
        ("cv", b"text", "Upload a PDF"),
        ("cv.pdf", b"not a pdf", "could not be read"),
        ("cv.docx", b"not a zip", "could not be read"),
        ("cv.pdf", make_pdf(""), "No text found"),
        ("cv.pdf", locked_pdf(), "password protected"),
        ("cv.txt", b"\xff\xfe\x00", "UTF-8"),
        ("cv.txt", b"x" * (MAX_FILE_BYTES + 1), "larger than 5 MB"),
    ],
)
def test_bad_files_get_a_clear_message(name, data, message):
    with pytest.raises(ResumeError, match=message):
        extract_resume(name, data)
