"""Anonymous usage counting with GoatCounter (https://compasscare.goatcounter.com).

Sends a tiny tracking pixel, only an event name and an optional partner tag.
No names, no ZIP codes, no cookies, no account. If GoatCounter is blocked or
down, the app works exactly the same.
"""

import re
import uuid

import streamlit as st

SITE = "compasscare"


def _clean(text):
    return re.sub(r"[^a-z0-9_-]", "", str(text).lower())[:40]


def capture_source():
    """Remember ?ref=partner-name from the link or QR code the person used."""
    if "ref" not in st.session_state:
        ref = st.query_params.get("ref", "")
        if isinstance(ref, list):
            ref = ref[0] if ref else ""
        st.session_state["ref"] = _clean(ref)


def track(event, once_key=None):
    """Record one event, at most once per session for the same once_key.

    Events: visit, search, booking. Each also gets a copy tagged with the
    partner, e.g. visit/mosque-sd.
    """
    seen = st.session_state.setdefault("_tracked", set())
    key = once_key or event
    if key in seen:
        return
    seen.add(key)
    ref = st.session_state.get("ref", "")
    names = [event]
    if ref:
        names.append(f"{event}/{ref}")
    imgs = "".join(
        f'<img src="https://{SITE}.goatcounter.com/count?e=true&p={n}&rnd={uuid.uuid4().hex[:8]}" '
        'width="1" height="1" alt="" style="position:absolute;opacity:0;pointer-events:none">'
        for n in names
    )
    st.html(imgs)
