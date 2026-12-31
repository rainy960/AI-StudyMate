"""Chibi graduate-cap cat mascot helper backed by transparent PNGs in assets/."""

import html
from ui.assets import asset_data_uri

CAT_POSES = {
    "sidebar_head": "cat_sidebar_head.png",
    "header_avatar": "cat_header_avatar.png",
    "waving": "cat_header_avatar.png",
    "reading_books": "cat_reading_books.png",
    "reading": "cat_reading_books.png",
    "sitting_books": "cat_sitting_books.png",
    "sleeping": "cat_sitting_books.png",
    "holding_chart": "cat_holding_chart.png",
    "celebrating": "cat_holding_chart.png",
    "chatting": "cat_chatting.png",
    "writing": "cat_writing.png",
    "thinking": "cat_thinking.png",
    "encouraging": "cat_sitting_books.png",
}


def cat_data_uri(pose: str = "header_avatar") -> str:
    """Return a base64 PNG data URI for the given cat pose."""
    filename = CAT_POSES.get(pose, "cat_header_avatar.png")
    return asset_data_uri(filename)


def cat_img_html(
    pose: str = "header_avatar",
    size: int = 64,
    alt: str = "AI StudyMate cat",
    extra_class: str = "",
) -> str:
    """Return an <img> tag with base64 PNG data URI so Streamlit never strips it."""
    uri = cat_data_uri(pose)
    cls = f"sm-cat-img {extra_class}".strip()
    return (
        f'<img src="{uri}" alt="{html.escape(alt)}" '
        f'class="{html.escape(cls)}" width="{int(size)}" '
        f'style="width:{int(size)}px;height:auto;object-fit:contain;flex-shrink:0;pointer-events:none;"/>'
    )


def render_cat(pose: str = "header_avatar", size: int = 68, caption: str = "") -> None:
    """Render the cat centered with an optional short caption."""
    import streamlit as st

    cap_html = f'<div class="sm-cat-caption">{html.escape(caption)}</div>' if caption else ""
    st.markdown(
        f'<div class="sm-cat-wrap">{cat_img_html(pose, size=size)}{cap_html}</div>',
        unsafe_allow_html=True,
    )
