"""Titles, descriptions and tags for each upload (rotated so posts don't look identical)."""
import random

TITLES = [
    "Only one of them isn't moving 👀 Can you find it?",
    "Find the one that's frozen in {n} seconds 🧠",
    "99% can't spot it in {n} seconds 😳",
    "Can you find who's NOT moving? 👀",
    "Eye test: one of them is frozen 🔍",
]
TAGS = ["puzzle", "brain teaser", "eye test", "find the difference", "iq test",
        "spot the odd one out", "optical puzzle", "challenge", "shorts"]
HASHTAGS = "#shorts #puzzle #brainteaser #eyetest #findit #iqtest #challenge"


def make(seed, countdown):
    r = random.Random(seed * 7919)
    title = r.choice(TITLES).format(n=countdown)
    desc = f"Did you find it before the reveal? Comment YES or NO 👇\nNew puzzle every day — follow for a harder one.\n\n{HASHTAGS}"
    caption = f"{title}\n\nComment YES or NO before the reveal 👇\n\n{HASHTAGS} #reels #viral"
    return dict(title=title[:100], description=desc, tags=TAGS, caption=caption)
