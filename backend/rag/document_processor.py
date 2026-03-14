"""
Enhanced document processor for Talk 2 Doc.

Handles:
- PDF text extraction (PyMuPDF for better fidelity than PyPDF)
- PDF image extraction → sent to Claude Vision for description
- PDF table extraction (pdfplumber) → converted to Markdown
- DOCX with images (python-docx) → images sent to Claude Vision
- DOCX tables → converted to Markdown
- TXT, CSV as before
"""

import uuid
import base64
import logging
import io
from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber
from docx import Document as DocxDocument
from docx.table import Table as DocxTable

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from config import CHUNK_SIZE, CHUNK_OVERLAP, AWS_REGION, BEDROCK_VISION_MODEL_ID

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}


def validate_file_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. "
            f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )
    return ext


# ── Vision: describe an image via Claude ───────────────────────
def _describe_image(image_bytes: bytes, media_type: str = "image/png", context: str = "") -> str:
    """Send an image to Claude Vision on Bedrock and get a text description."""
    import boto3

    client = boto3.client("bedrock-runtime", region_name=AWS_REGION)
    b64 = base64.b64encode(image_bytes).decode("utf-8")

    prompt = (
        "Describe this image in detail for a document Q&A system. "
        "Extract ALL text visible in the image exactly as written. "
        "If it contains a table, reproduce it in Markdown table format. "
        "If it contains a chart or diagram, describe the data, labels, axes, and relationships. "
        "If it contains a flowchart or process diagram, list each step and connection. "
        "Be thorough — this description will be the only representation of this image."
    )
    if context:
        prompt += f"\n\nDocument context around this image: {context[:500]}"

    try:
        response = client.converse(
            modelId=BEDROCK_VISION_MODEL_ID,
            messages=[{
                "role": "user",
                "content": [
                    {"image": {"format": media_type.split("/")[-1], "source": {"bytes": image_bytes}}},
                    {"text": prompt},
                ],
            }],
            inferenceConfig={"maxTokens": 2048, "temperature": 0},
        )
        description = response["output"]["message"]["content"][0]["text"]
        logger.info(f"Image described: {len(description)} chars")
        return description
    except Exception as e:
        logger.warning(f"Vision API failed for image: {e}")
        return "[Image could not be processed]"


# ── PDF Processing ─────────────────────────────────────────────
def _extract_pdf_tables(file_path: str) -> dict[int, list[str]]:
    """Extract tables from each page using pdfplumber → Markdown format."""
    tables_by_page: dict[int, list[str]] = {}

    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_tables = page.extract_tables()
                if not page_tables:
                    continue
                md_tables = []
                for table in page_tables:
                    if not table or len(table) < 2:
                        continue
                    # Clean cells
                    cleaned = []
                    for row in table:
                        cleaned.append([str(cell).strip() if cell else "" for cell in row])

                    # Build Markdown table
                    header = cleaned[0]
                    md = "| " + " | ".join(header) + " |\n"
                    md += "| " + " | ".join(["---"] * len(header)) + " |\n"
                    for row in cleaned[1:]:
                        # Pad row if shorter than header
                        padded = row + [""] * (len(header) - len(row))
                        md += "| " + " | ".join(padded[:len(header)]) + " |\n"
                    md_tables.append(md.strip())

                if md_tables:
                    tables_by_page[page_num] = md_tables
    except Exception as e:
        logger.warning(f"Table extraction failed: {e}")

    total = sum(len(v) for v in tables_by_page.values())
    logger.info(f"Extracted {total} tables from {len(tables_by_page)} pages")
    return tables_by_page


def _extract_pdf_images(file_path: str) -> dict[int, list[str]]:
    """Extract images from PDF pages using PyMuPDF, describe via Vision."""
    images_by_page: dict[int, list[str]] = {}

    try:
        doc = fitz.open(file_path)
        for page_num in range(len(doc)):
            page = doc[page_num]
            image_list = page.get_images(full=True)

            if not image_list:
                continue

            descriptions = []
            # Get surrounding text for context
            page_text = page.get_text("text")[:500]

            for img_index, img_info in enumerate(image_list):
                xref = img_info[0]
                try:
                    base_image = doc.extract_image(xref)
                    if not base_image:
                        continue

                    image_bytes = base_image["image"]
                    ext = base_image.get("ext", "png")
                    media_type = f"image/{ext}" if ext != "jpg" else "image/jpeg"

                    # Skip tiny images (likely icons/bullets, < 5KB)
                    if len(image_bytes) < 5000:
                        continue

                    desc = _describe_image(image_bytes, media_type, context=page_text)
                    descriptions.append(f"[Image {img_index + 1} on page {page_num + 1}]:\n{desc}")
                except Exception as e:
                    logger.warning(f"Failed to process image {img_index} on page {page_num}: {e}")

            if descriptions:
                images_by_page[page_num] = descriptions

        doc.close()
    except Exception as e:
        logger.warning(f"Image extraction failed: {e}")

    total = sum(len(v) for v in images_by_page.values())
    logger.info(f"Extracted and described {total} images from {len(images_by_page)} pages")
    return images_by_page


def load_pdf(file_path: str) -> list[Document]:
    """Load PDF with text + tables + images all merged per page."""
    doc = fitz.open(file_path)
    tables_by_page = _extract_pdf_tables(file_path)
    images_by_page = _extract_pdf_images(file_path)

    documents = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text").strip()

        # Append table content
        if page_num in tables_by_page:
            text += "\n\n--- Tables on this page ---\n"
            for table_md in tables_by_page[page_num]:
                text += "\n" + table_md + "\n"

        # Append image descriptions
        if page_num in images_by_page:
            text += "\n\n--- Images on this page ---\n"
            for img_desc in images_by_page[page_num]:
                text += "\n" + img_desc + "\n"

        if text.strip():
            documents.append(Document(
                page_content=text,
                metadata={"page": page_num, "source": file_path},
            ))

    doc.close()
    logger.info(f"PDF: {len(documents)} pages with text+tables+images")
    return documents


# ── DOCX Processing ────────────────────────────────────────────
def _docx_table_to_markdown(table: DocxTable) -> str:
    """Convert a python-docx table to Markdown."""
    rows = []
    for row in table.rows:
        cells = [cell.text.strip() for cell in row.cells]
        rows.append(cells)

    if len(rows) < 1:
        return ""

    max_cols = max(len(r) for r in rows)
    # Pad rows
    rows = [r + [""] * (max_cols - len(r)) for r in rows]

    md = "| " + " | ".join(rows[0]) + " |\n"
    md += "| " + " | ".join(["---"] * max_cols) + " |\n"
    for row in rows[1:]:
        md += "| " + " | ".join(row) + " |\n"
    return md.strip()


def load_docx(file_path: str) -> list[Document]:
    """Load DOCX with paragraphs, tables, and images."""
    docx = DocxDocument(file_path)
    parts = []

    # Extract paragraphs and tables in document order
    for element in docx.element.body:
        tag = element.tag.split("}")[-1] if "}" in element.tag else element.tag

        if tag == "p":
            # Paragraph
            from docx.oxml.ns import qn
            texts = [node.text for node in element.iter(qn("w:t")) if node.text]
            para_text = "".join(texts).strip()
            if para_text:
                parts.append(para_text)

        elif tag == "tbl":
            # Table
            from docx.table import Table as DocxTableClass
            table = DocxTableClass(element, docx)
            md = _docx_table_to_markdown(table)
            if md:
                parts.append(f"\n--- Table ---\n{md}\n")

    # Extract images from DOCX
    image_descriptions = []
    for rel in docx.part.rels.values():
        if "image" in rel.reltype:
            try:
                image_data = rel.target_part.blob
                content_type = rel.target_part.content_type or "image/png"
                if len(image_data) < 5000:
                    continue
                desc = _describe_image(image_data, content_type)
                image_descriptions.append(f"[Embedded Image]:\n{desc}")
            except Exception as e:
                logger.warning(f"Failed to extract DOCX image: {e}")

    # Combine all text
    full_text = "\n".join(parts)
    if image_descriptions:
        full_text += "\n\n--- Images in document ---\n"
        full_text += "\n".join(image_descriptions)

    documents = []
    if full_text.strip():
        documents.append(Document(
            page_content=full_text,
            metadata={"source": file_path},
        ))

    logger.info(f"DOCX: {len(parts)} text/table sections, {len(image_descriptions)} images")
    return documents


# ── TXT / CSV ──────────────────────────────────────────────────
def load_text(file_path: str) -> list[Document]:
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    return [Document(page_content=text, metadata={"source": file_path})]


def load_csv(file_path: str) -> list[Document]:
    """Load CSV and convert to Markdown table for better structure."""
    import csv

    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return []

    # Build Markdown table
    header = rows[0]
    md = "| " + " | ".join(header) + " |\n"
    md += "| " + " | ".join(["---"] * len(header)) + " |\n"
    for row in rows[1:]:
        padded = row + [""] * (len(header) - len(row))
        md += "| " + " | ".join(padded[:len(header)]) + " |\n"

    return [Document(page_content=md, metadata={"source": file_path})]


# ── Main loader ────────────────────────────────────────────────
def load_document(file_path: str) -> list[Document]:
    ext = Path(file_path).suffix.lower()
    loaders = {
        ".pdf": load_pdf,
        ".docx": load_docx,
        ".txt": load_text,
        ".csv": load_csv,
    }
    loader = loaders.get(ext)
    if not loader:
        raise ValueError(f"No loader for extension: {ext}")

    docs = loader(file_path)
    logger.info(f"Loaded {len(docs)} sections from {Path(file_path).name}")
    return docs


# ── Chunking ───────────────────────────────────────────────────
def chunk_documents(
    docs: list[Document],
    document_id: str,
    document_name: str,
) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
        is_separator_regex=False,
    )

    chunks = splitter.split_documents(docs)

    for idx, chunk in enumerate(chunks):
        chunk.metadata.update({
            "document_id": document_id,
            "document_name": document_name,
            "chunk_index": idx,
            "total_chunks": len(chunks),
            "char_count": len(chunk.page_content),
        })
        if "page" in chunk.metadata:
            chunk.metadata["page_number"] = chunk.metadata.pop("page") + 1

    logger.info(
        f"Split '{document_name}' into {len(chunks)} chunks "
        f"(chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})"
    )
    return chunks


def process_upload(file_path: str, original_filename: str) -> tuple[str, list[Document]]:
    document_id = str(uuid.uuid4())
    docs = load_document(file_path)
    chunks = chunk_documents(docs, document_id, original_filename)
    return document_id, chunks
