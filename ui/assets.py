"""Cached base64 asset loader for PNG and SVG files in assets/."""

import base64
import html
from functools import lru_cache
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


@lru_cache(maxsize=64)
def asset_data_uri(filename: str) -> str:
    """Read an asset from assets/ and return a base64 data URI."""
    path = ASSETS_DIR / filename
    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    if filename.lower().endswith(".svg"):
        return f"data:image/svg+xml;base64,{b64}"
    return f"data:image/png;base64,{b64}"


def asset_img_html(
    filename: str,
    width: int | None = None,
    height: int | None = None,
    alt: str = "",
    css_class: str = "",
    extra_style: str = "",
) -> str:
    """Return an <img> tag embedding the asset as a base64 data URI."""
    uri = asset_data_uri(filename)
    styles = ["object-fit:contain", "flex-shrink:0", "pointer-events:none"]
    if width is not None:
        styles.append(f"width:{int(width)}px")
    if height is not None:
        styles.append(f"height:{int(height)}px")
    if extra_style:
        styles.append(extra_style)
    cls_attr = f' class="{html.escape(css_class)}"' if css_class else ""
    w_attr = f' width="{int(width)}"' if width is not None else ""
    h_attr = f' height="{int(height)}"' if height is not None else ""
    return (
        f'<img src="{uri}" alt="{html.escape(alt)}"{cls_attr}{w_attr}{h_attr} '
        f'style="{";".join(styles)};"/>'
    )
