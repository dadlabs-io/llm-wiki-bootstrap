"""Tiny test-written files a converter can read: a one-page PDF, a multi-page PDF of text lines, a one-slide
PowerPoint deck, a 1x1 PNG.
Shared by tests/scripts/test_drive_files.py and the wiki-cycle suite's Drive case. Never shipped."""
from __future__ import annotations

import io


def tiny_pdf(text: str) -> bytes:
    """A one-page PDF whose text pdftotext / pypdf can read."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    stream = f"BT /F1 18 Tf 72 720 Td ({text}) Tj ET".encode()
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        body = (f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream") if o is None else o.encode()
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def lines_pdf(pages: list[list[str]]) -> bytes:
    """A PDF with one page per item of `pages`, one text line per item of a page (each at its own height, in a small
    font whose size changes from one line to the next, so pdftotext keeps each line apart; 50 fit), for a page that must read like a saved web page: furniture, tags, a title."""
    # objects 1 to 3: the catalog, the page tree, the font; then a page object and its stream object for each page
    first_page = 4
    objs: list[str | None] = ["<< /Type /Catalog /Pages 2 0 R >>",
                              f"<< /Type /Pages /Kids [{' '.join(f'{first_page + 2 * i} 0 R' for i in range(len(pages)))}]"
                              f" /Count {len(pages)} >>",
                              "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    streams: list[bytes] = []
    for i, lines in enumerate(pages):
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {first_page + 1 + 2 * i} 0 R"
                    f" /Resources << /Font << /F1 3 0 R >> >> >>")
        objs.append(None)
        shown = "".join("BT /F1 {} Tf {} {} Td ({}) Tj ET\n".format(
            8 + (n * 5) % 7, 72, 760 - 15 * n, ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")) for n, ln in enumerate(lines))
        streams.append(shown.encode("latin-1"))
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        if o is None:
            stream = streams[(i - first_page - 1) // 2]
            body = f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"endstream"
        else:
            body = o.encode()
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def tiny_pptx(text: str) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = "Deck title"
    slide.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(1)).text_frame.text = text
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")
