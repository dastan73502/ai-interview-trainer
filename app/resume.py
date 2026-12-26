"""Turn an uploaded resume into plain text. Files are read in memory and never stored."""

import io
import re
import zipfile

from docx import Document
from pypdf import PdfReader

from app.models import MAX_RESUME_CHARS, ResumeText

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_UNPACKED_BYTES = 50 * 1024 * 1024
MAX_PDF_PAGES = 15

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LINK = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github|t)\.(?:com|me)/\S+", re.IGNORECASE)
PHONE = re.compile(r"(?<![\w.])\+?\(?\d[\d ()\-.]{7,}\d(?!\w)")
YEAR_RANGE = re.compile(r"^(?:\d{1,2}[./-])?(?:19|20)\d{2}\s*[-.]\s*(?:\d{1,2}[./-])?(?:19|20)\d{2}$")


class ResumeError(ValueError):
    """The file could not be used. The message is safe to show to the person."""


def _pdf_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        raise ResumeError("This PDF is password protected. Upload an unlocked copy.")
    return "\n".join(page.extract_text() or "" for page in reader.pages[:MAX_PDF_PAGES])


def _docx_text(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNPACKED_BYTES:
            raise ResumeError("This document is too large to read.")
    document = Document(io.BytesIO(data))
    lines = []
    for block in document.iter_inner_content():
        if hasattr(block, "rows"):
            for row in block.rows:
                lines.append(" | ".join(dict.fromkeys(cell.text.strip() for cell in row.cells)))
        else:
            lines.append(block.text)
    return "\n".join(lines)


def _plain_text(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ResumeError("Save the text file as UTF-8 and try again.") from None


READERS = {".pdf": _pdf_text, ".docx": _docx_text, ".txt": _plain_text, ".md": _plain_text}


def remove_contacts(text: str) -> str:
    """Drop emails, links and phone numbers. Names and addresses are not detected."""
    text = LINK.sub("[link]", EMAIL.sub("[email]", text))

    def hide(match: re.Match) -> str:
        found = match.group()
        is_phone = sum(c.isdigit() for c in found) >= 9 and not YEAR_RANGE.match(found)
        return "[phone]" if is_phone else found

    return PHONE.sub(hide, text)


def extract_resume(filename: str, data: bytes) -> ResumeText:
    if len(data) > MAX_FILE_BYTES:
        raise ResumeError("The file is larger than 5 MB.")
    suffix = "." + filename.rsplit(".", 1)[-1].lower()
    reader = READERS.get(suffix)
    if reader is None:
        raise ResumeError("Upload a PDF, DOCX, TXT or MD file.")
    try:
        raw = reader(data)
    except ResumeError:
        raise
    except Exception as exc:  # the parsers raise many types on damaged files
        raise ResumeError("This file could not be read. It may be damaged.") from exc

    text = re.sub(r"[ \t]+", " ", raw.replace("\x00", ""))
    text = re.sub(r"\s*\n\s*", "\n", text).strip()
    if not text:
        raise ResumeError("No text found. If this is a scan, paste the text instead.")
    text = remove_contacts(text)
    return ResumeText(text=text[:MAX_RESUME_CHARS], truncated=len(text) > MAX_RESUME_CHARS)
