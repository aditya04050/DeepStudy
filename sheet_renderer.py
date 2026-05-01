"""
Sheet Renderer Module.
Converts markdown study-sheet content into a premium, high-resolution
(4K or 8K) PNG image suitable for offline study.
Uses Pillow for rendering with a modern dark-theme design.
"""

import io
import os
import re
import textwrap
from PIL import Image, ImageDraw, ImageFont

# ---------- colour palette (dark premium theme) ----------
BG_PRIMARY = (13, 17, 23)        # #0d1117
BG_SECONDARY = (22, 27, 34)      # #161b22
BG_CODE = (33, 38, 45)           # #21262d
ACCENT_CYAN = (0, 210, 255)      # #00d2ff
ACCENT_PURPLE = (122, 92, 255)   # #7a5cff
ACCENT_GREEN = (126, 231, 135)   # #7ee787
ACCENT_ORANGE = (240, 136, 62)   # #f0883e
TEXT_PRIMARY = (201, 209, 217)    # #c9d1d9
TEXT_SECONDARY = (139, 148, 158)  # #8b949e
HEADER_BLUE = (88, 166, 255)     # #58a6ff
DIVIDER_COLOR = (48, 54, 61)     # #30363d
BULLET_COLOR = ACCENT_GREEN
SUB_BULLET_COLOR = (210, 168, 255)  # #d2a8ff

# ---------- resolution presets ----------
RESOLUTIONS = {
    "4K": {"width": 3840, "margin": 180, "title": 80, "h1": 64, "h2": 52, "h3": 44, "body": 34, "code": 30, "small": 24, "line_gap": 1.55},
    "8K": {"width": 7680, "margin": 360, "title": 160, "h1": 128, "h2": 104, "h3": 88, "body": 68, "code": 60, "small": 48, "line_gap": 1.55},
}


def _load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Try to load a Windows system font, fall back to default."""
    candidates = {
        "regular": ["segoeui.ttf", "arial.ttf", "calibri.ttf"],
        "bold": ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"],
        "code": ["consola.ttf", "cour.ttf"],
        "code_bold": ["consolab.ttf", "courbd.ttf"],
    }
    font_dir = r"C:\Windows\Fonts"
    for fname in candidates.get(name, candidates["regular"]):
        path = os.path.join(font_dir, fname)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    # Fallback
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def _parse_inline(text: str):
    """
    Parse inline **bold** and `code` formatting.
    Returns list of (text, style) tuples where style is 'normal', 'bold', or 'code'.
    """
    parts = []
    pattern = r"(\*\*.*?\*\*|`[^`]+`)"
    last = 0
    for m in re.finditer(pattern, text):
        if m.start() > last:
            parts.append((text[last : m.start()], "normal"))
        matched = m.group()
        if matched.startswith("**"):
            parts.append((matched[2:-2], "bold"))
        else:
            parts.append((matched[1:-1], "code"))
        last = m.end()
    if last < len(text):
        parts.append((text[last:], "normal"))
    return parts if parts else [("", "normal")]


def _measure_inline(parts, fonts):
    """Measure total width of inline-formatted parts."""
    w = 0
    for txt, style in parts:
        font = fonts.get(style, fonts["normal"])
        bbox = font.getbbox(txt)
        w += bbox[2] - bbox[0]
    return w


def _draw_inline(draw, parts, x, y, fonts, fill=TEXT_PRIMARY):
    """Draw inline-formatted parts, returns final x position."""
    cx = x
    for txt, style in parts:
        font = fonts.get(style, fonts["normal"])
        if style == "code":
            bbox = font.getbbox(txt)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.rounded_rectangle(
                [cx - 6, y - 4, cx + tw + 6, y + th + 6],
                radius=8,
                fill=BG_CODE,
            )
            draw.text((cx, y), txt, font=font, fill=ACCENT_ORANGE)
            cx += tw + 14
        else:
            draw.text((cx, y), txt, font=font, fill=fill)
            bbox = font.getbbox(txt)
            cx += bbox[2] - bbox[0]
    return cx


def _wrap_text(text: str, font, max_width: int) -> list:
    """Word-wrap a line of text to fit within max_width pixels."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = []
    for word in words:
        test = " ".join(current + [word])
        bbox = font.getbbox(test)
        if (bbox[2] - bbox[0]) <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines if lines else [""]


def _parse_elements(content: str) -> list:
    """
    Parse markdown content into renderable elements.
    Each element is a dict with 'type' and relevant data.
    """
    elements = []
    lines = content.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("### "):
            elements.append({"type": "h3", "text": stripped[4:]})
        elif stripped.startswith("## "):
            elements.append({"type": "h2", "text": stripped[3:]})
        elif stripped.startswith("# "):
            elements.append({"type": "h1", "text": stripped[2:]})
        elif stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            elements.append({"type": "code_block", "text": "\n".join(code_lines)})
        elif stripped.startswith("> "):
            quote_lines = [stripped[2:]]
            while i + 1 < len(lines) and lines[i + 1].strip().startswith("> "):
                i += 1
                quote_lines.append(lines[i].strip()[2:])
            elements.append({"type": "blockquote", "text": "\n".join(quote_lines)})
        elif stripped.startswith("---") or stripped.startswith("***"):
            elements.append({"type": "hr"})
        elif re.match(r"^\d+\.\s", stripped):
            elements.append({"type": "numbered", "text": stripped})
        elif stripped.startswith("- ") or stripped.startswith("* "):
            elements.append({"type": "bullet", "text": stripped[2:]})
        elif stripped.startswith("  - ") or stripped.startswith("  * ") or stripped.startswith("    - "):
            clean = re.sub(r"^\s*[-*]\s", "", stripped)
            elements.append({"type": "sub_bullet", "text": clean})
        elif stripped.startswith("|") and "|" in stripped[1:]:
            # Table row
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^[-:]+$", c) for c in cells):
                elements.append({"type": "table_sep"})
            else:
                elements.append({"type": "table_row", "cells": cells})
        elif stripped == "":
            elements.append({"type": "blank"})
        else:
            elements.append({"type": "text", "text": stripped})
        i += 1
    return elements


def render_sheet_to_image(title: str, content: str, resolution: str = "4K") -> bytes:
    """
    Render a study sheet as a high-resolution PNG image.

    Args:
        title: The sheet title (e.g., "Python - Day 3: Functions").
        content: The full markdown content of the sheet.
        resolution: "4K" or "8K".

    Returns:
        PNG image as bytes.
    """
    cfg = RESOLUTIONS.get(resolution, RESOLUTIONS["4K"])
    W = cfg["width"]
    MARGIN = cfg["margin"]
    CONTENT_W = W - 2 * MARGIN
    LINE_GAP = cfg["line_gap"]

    # Load fonts
    fonts = {
        "title": _load_font("bold", cfg["title"]),
        "h1": _load_font("bold", cfg["h1"]),
        "h2": _load_font("bold", cfg["h2"]),
        "h3": _load_font("bold", cfg["h3"]),
        "normal": _load_font("regular", cfg["body"]),
        "bold": _load_font("bold", cfg["body"]),
        "code": _load_font("code", cfg["code"]),
        "code_bold": _load_font("code_bold", cfg["code"]),
        "small": _load_font("regular", cfg["small"]),
    }

    elements = _parse_elements(content)

    # ---- PASS 1: calculate total height ----
    y = MARGIN
    # Title area
    y += int(cfg["title"] * 1.2)  # title text
    y += int(cfg["title"] * 0.3)  # underline gap
    y += int(cfg["title"] * 0.8)  # spacing after title

    def _text_height(text, font, max_w, gap_mul=LINE_GAP):
        wrapped = _wrap_text(text, font, max_w)
        fh = font.getbbox("Ay")[3]
        return int(len(wrapped) * fh * gap_mul)

    for el in elements:
        t = el["type"]
        if t == "h1":
            y += int(cfg["h1"] * 0.6)  # space before
            y += _text_height(el["text"], fonts["h1"], CONTENT_W)
            y += int(cfg["h1"] * 0.3)
        elif t == "h2":
            y += int(cfg["h2"] * 0.5)
            y += _text_height(el["text"], fonts["h2"], CONTENT_W)
            y += int(cfg["h2"] * 0.3)
        elif t == "h3":
            y += int(cfg["h3"] * 0.4)
            y += _text_height(el["text"], fonts["h3"], CONTENT_W)
            y += int(cfg["h3"] * 0.25)
        elif t == "text":
            y += _text_height(el["text"], fonts["normal"], CONTENT_W)
            y += int(cfg["body"] * 0.3)
        elif t in ("bullet", "numbered"):
            y += _text_height(el["text"], fonts["normal"], CONTENT_W - int(cfg["body"] * 1.5))
            y += int(cfg["body"] * 0.2)
        elif t == "sub_bullet":
            y += _text_height(el["text"], fonts["normal"], CONTENT_W - int(cfg["body"] * 3))
            y += int(cfg["body"] * 0.2)
        elif t == "code_block":
            code_lines = el["text"].split("\n")
            fh = fonts["code"].getbbox("Ay")[3]
            y += int(cfg["code"] * 0.4)  # padding top
            y += int(len(code_lines) * fh * 1.4)
            y += int(cfg["code"] * 0.8)  # padding bottom + gap
        elif t == "blockquote":
            y += int(cfg["body"] * 0.3)
            y += _text_height(el["text"], fonts["normal"], CONTENT_W - int(cfg["body"] * 2))
            y += int(cfg["body"] * 0.5)
        elif t == "hr":
            y += int(cfg["body"] * 1.5)
        elif t == "table_row":
            y += int(cfg["body"] * 1.8)
        elif t == "table_sep":
            y += int(cfg["body"] * 0.3)
        elif t == "blank":
            y += int(cfg["body"] * 0.5)

    # Footer
    y += int(cfg["small"] * 3)
    TOTAL_H = y + MARGIN

    # ---- PASS 2: render ----
    img = Image.new("RGB", (W, TOTAL_H), BG_PRIMARY)
    draw = ImageDraw.Draw(img)

    # Subtle gradient overlay at top
    for gy in range(min(400, TOTAL_H)):
        alpha = 1 - gy / 400
        r = int(BG_PRIMARY[0] + (ACCENT_PURPLE[0] - BG_PRIMARY[0]) * alpha * 0.08)
        g = int(BG_PRIMARY[1] + (ACCENT_PURPLE[1] - BG_PRIMARY[1]) * alpha * 0.08)
        b = int(BG_PRIMARY[2] + (ACCENT_PURPLE[2] - BG_PRIMARY[2]) * alpha * 0.08)
        draw.line([(0, gy), (W, gy)], fill=(r, g, b))

    cy = MARGIN

    # ---- Draw title ----
    draw.text((MARGIN, cy), title, font=fonts["title"], fill=TEXT_PRIMARY)
    cy += int(cfg["title"] * 1.2)

    # Gradient underline
    bar_h = max(4, cfg["title"] // 16)
    bar_w = min(CONTENT_W, int(CONTENT_W * 0.6))
    for bx in range(bar_w):
        ratio = bx / bar_w
        r = int(ACCENT_CYAN[0] + (ACCENT_PURPLE[0] - ACCENT_CYAN[0]) * ratio)
        g = int(ACCENT_CYAN[1] + (ACCENT_PURPLE[1] - ACCENT_CYAN[1]) * ratio)
        b = int(ACCENT_CYAN[2] + (ACCENT_PURPLE[2] - ACCENT_CYAN[2]) * ratio)
        draw.line([(MARGIN + bx, cy), (MARGIN + bx, cy + bar_h)], fill=(r, g, b))
    cy += int(cfg["title"] * 0.3) + bar_h
    cy += int(cfg["title"] * 0.5)

    # ---- Draw elements ----
    def _draw_wrapped(text, font, x, y, max_w, fill=TEXT_PRIMARY):
        """Draw word-wrapped text, returns new y position."""
        lines = _wrap_text(text, font, max_w)
        fh = font.getbbox("Ay")[3]
        for ln in lines:
            parts = _parse_inline(ln)
            _draw_inline(draw, parts, x, y, fonts, fill=fill)
            y += int(fh * LINE_GAP)
        return y

    for el in elements:
        t = el["type"]

        if t == "h1":
            cy += int(cfg["h1"] * 0.6)
            cy = _draw_wrapped(el["text"], fonts["h1"], MARGIN, cy, CONTENT_W, fill=HEADER_BLUE)
            cy += int(cfg["h1"] * 0.3)

        elif t == "h2":
            cy += int(cfg["h2"] * 0.5)
            # Small accent bar before h2
            draw.rectangle(
                [MARGIN, cy, MARGIN + 8, cy + int(cfg["h2"] * 1.1)],
                fill=ACCENT_CYAN,
            )
            cy = _draw_wrapped(el["text"], fonts["h2"], MARGIN + 24, cy, CONTENT_W - 24, fill=HEADER_BLUE)
            cy += int(cfg["h2"] * 0.3)

        elif t == "h3":
            cy += int(cfg["h3"] * 0.4)
            cy = _draw_wrapped(el["text"], fonts["h3"], MARGIN, cy, CONTENT_W, fill=ACCENT_CYAN)
            cy += int(cfg["h3"] * 0.25)

        elif t == "text":
            cy = _draw_wrapped(el["text"], fonts["normal"], MARGIN, cy, CONTENT_W)
            cy += int(cfg["body"] * 0.3)

        elif t == "bullet":
            dot_r = max(6, cfg["body"] // 5)
            indent = int(cfg["body"] * 1.5)
            draw.ellipse(
                [MARGIN + dot_r, cy + cfg["body"] // 3, MARGIN + dot_r * 3, cy + cfg["body"] // 3 + dot_r * 2],
                fill=BULLET_COLOR,
            )
            cy = _draw_wrapped(el["text"], fonts["normal"], MARGIN + indent, cy, CONTENT_W - indent)
            cy += int(cfg["body"] * 0.2)

        elif t == "numbered":
            indent = int(cfg["body"] * 1.5)
            num_match = re.match(r"(\d+\.)\s*(.*)", el["text"])
            if num_match:
                draw.text((MARGIN, cy), num_match.group(1), font=fonts["bold"], fill=ACCENT_CYAN)
                cy = _draw_wrapped(num_match.group(2), fonts["normal"], MARGIN + indent, cy, CONTENT_W - indent)
            else:
                cy = _draw_wrapped(el["text"], fonts["normal"], MARGIN + indent, cy, CONTENT_W - indent)
            cy += int(cfg["body"] * 0.2)

        elif t == "sub_bullet":
            indent = int(cfg["body"] * 3)
            tri_sz = max(5, cfg["body"] // 6)
            bx = MARGIN + int(cfg["body"] * 1.8)
            by = cy + cfg["body"] // 3 + tri_sz // 2
            draw.polygon(
                [(bx, by - tri_sz), (bx + tri_sz, by), (bx, by + tri_sz)],
                fill=SUB_BULLET_COLOR,
            )
            cy = _draw_wrapped(el["text"], fonts["normal"], MARGIN + indent, cy, CONTENT_W - indent)
            cy += int(cfg["body"] * 0.2)

        elif t == "code_block":
            code_lines = el["text"].split("\n")
            fh = fonts["code"].getbbox("Ay")[3]
            pad = int(cfg["code"] * 0.6)
            block_h = int(len(code_lines) * fh * 1.4) + pad * 2
            # Background
            draw.rounded_rectangle(
                [MARGIN, cy, MARGIN + CONTENT_W, cy + block_h],
                radius=16,
                fill=BG_CODE,
            )
            # Left accent border
            draw.rounded_rectangle(
                [MARGIN, cy, MARGIN + 6, cy + block_h],
                radius=3,
                fill=ACCENT_ORANGE,
            )
            code_y = cy + pad
            for cl in code_lines:
                draw.text((MARGIN + pad + 10, code_y), cl, font=fonts["code"], fill=ACCENT_GREEN)
                code_y += int(fh * 1.4)
            cy += block_h + int(cfg["code"] * 0.4)

        elif t == "blockquote":
            pad = int(cfg["body"] * 0.6)
            bq_lines = _wrap_text(el["text"], fonts["normal"], CONTENT_W - int(cfg["body"] * 2))
            fh = fonts["normal"].getbbox("Ay")[3]
            block_h = int(len(bq_lines) * fh * LINE_GAP) + pad * 2
            # Background
            draw.rounded_rectangle(
                [MARGIN, cy, MARGIN + CONTENT_W, cy + block_h],
                radius=12,
                fill=(22, 27, 44),
            )
            # Left accent
            draw.rectangle(
                [MARGIN, cy, MARGIN + 6, cy + block_h],
                fill=ACCENT_PURPLE,
            )
            bq_y = cy + pad
            for bl in bq_lines:
                draw.text((MARGIN + pad + 14, bq_y), bl, font=fonts["normal"], fill=SUB_BULLET_COLOR)
                bq_y += int(fh * LINE_GAP)
            cy += block_h + int(cfg["body"] * 0.3)

        elif t == "hr":
            cy += int(cfg["body"] * 0.6)
            mid = cy
            hr_w = int(CONTENT_W * 0.8)
            for hx in range(hr_w):
                ratio = hx / hr_w
                r = int(ACCENT_CYAN[0] + (ACCENT_PURPLE[0] - ACCENT_CYAN[0]) * ratio)
                g = int(ACCENT_CYAN[1] + (ACCENT_PURPLE[1] - ACCENT_CYAN[1]) * ratio)
                b = int(ACCENT_CYAN[2] + (ACCENT_PURPLE[2] - ACCENT_CYAN[2]) * ratio)
                draw.point((MARGIN + hx, mid), fill=(r, g, b))
                draw.point((MARGIN + hx, mid + 1), fill=(r, g, b))
            cy += int(cfg["body"] * 0.9)

        elif t == "table_row":
            cells = el.get("cells", [])
            if cells:
                col_w = CONTENT_W // len(cells)
                for idx, cell in enumerate(cells):
                    cx_cell = MARGIN + idx * col_w + 10
                    draw.text((cx_cell, cy), cell, font=fonts["normal"], fill=TEXT_PRIMARY)
                # Row bottom border
                draw.line(
                    [(MARGIN, cy + int(cfg["body"] * 1.5)), (MARGIN + CONTENT_W, cy + int(cfg["body"] * 1.5))],
                    fill=DIVIDER_COLOR,
                    width=2,
                )
            cy += int(cfg["body"] * 1.8)

        elif t == "table_sep":
            draw.line(
                [(MARGIN, cy), (MARGIN + CONTENT_W, cy)],
                fill=DIVIDER_COLOR,
                width=3,
            )
            cy += int(cfg["body"] * 0.3)

        elif t == "blank":
            cy += int(cfg["body"] * 0.5)

    # ---- Footer ----
    cy += int(cfg["small"] * 1.5)
    footer = "Generated by Deep Study Path Generator  •  Multi-AI Cross-Referenced Content"
    fbbox = fonts["small"].getbbox(footer)
    fw = fbbox[2] - fbbox[0]
    draw.text(((W - fw) // 2, cy), footer, font=fonts["small"], fill=TEXT_SECONDARY)

    # Crop to actual content height
    final_h = min(cy + MARGIN, TOTAL_H)
    img = img.crop((0, 0, W, final_h))

    # Save to bytes
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    buf.seek(0)
    return buf.getvalue()
