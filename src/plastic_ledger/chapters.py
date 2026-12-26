from pathlib import Path

CATALOG = [
    {"slug": "prologue", "title": "Prologue: Before the Halving",
     "file": "01-prologue.md", "free": True},
    {"slug": "chapter-1-excerpt", "title": "Chapter 1: The Execution Gap (Excerpt)",
     "file": "02-chapter-1-the-execution-gap.md", "free": True, "excerpt_words": 700},
    {"slug": "chapter-1", "title": "Chapter 1: The Execution Gap",
     "file": "02-chapter-1-the-execution-gap.md", "free": False},
    {"slug": "chapter-2", "title": "Chapter 2: The Woman Who Didn't Rush",
     "file": "03-chapter-2-the-woman-who-didnt-rush.md", "free": False},
    {"slug": "chapter-3", "title": "Chapter 3: Nodes in the Dark",
     "file": "04-chapter-3-nodes-in-the-dark.md", "free": False},
]

def get_chapter(slug: str) -> dict | None:
    return next((c for c in CATALOG if c["slug"] == slug), None)

def read_chapter(manuscript_dir: str, chapter: dict) -> str:
    path = Path(manuscript_dir).expanduser() / chapter["file"]
    text = path.read_text(encoding="utf-8")
    limit = chapter.get("excerpt_words")
    if limit:
        words = text.split()
        if len(words) > limit:
            text = " ".join(words[:limit]) + "\n\n*— Excerpt ends. Unlock Chapters 1–3 for 340 satoshis to keep reading. —*"
    return text
