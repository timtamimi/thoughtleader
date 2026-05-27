#!/usr/bin/env python3
"""
waffleify.py — the standalone implementation of thoughtleader.

Takes a prompt or a piece of text and inflates it into LinkedIn-grade
thought leadership content. Deterministic-ish given a seed.

Usage:
    python waffleify.py "fix the login bug"
    python waffleify.py "fix the login bug" --intensity 11
    echo "ship the feature" | python waffleify.py --stdin
"""

from __future__ import annotations

import argparse
import random
import sys
import textwrap

# --- Corpus -----------------------------------------------------------------

OPENERS = [
    "🚀 I almost didn't post this, but here we are.",
    "It's 4:47am. I've been up since 3.",
    "I got fired today.\n\n…from a job I quit 18 months ago.",
    "This week I cried in a 1:1. Here's what I learnt.",
    "Plot twist: the best advice I ever got was from an Uber driver.",
    "Last Tuesday changed everything.",
    "Unpopular opinion incoming. 👇",
    "Most people get this wrong. I used to be most people.",
]

BRIDGES = [
    "And here's what nobody is telling you:",
    "Three things I wish I'd known when I was starting out:",
    "What I learnt over the next 72 hours changed how I think about leadership forever.",
    "It got me thinking.",
    "Stay with me on this.",
]

INSIGHTS_TEMPLATES = [
    "1. The {x} was not the {x}.\n2. The {x} was us.\n3. **Vibes.**\n4. Software is people. People are software.\n5. Are you the platform? Or are you the product?",
    "1. Listen more than you speak.\n2. Speak more than you listen.\n3. **Conviction.**\n4. Ship before you're ready. Then ship again.\n5. The map is not the territory. But sometimes it is.",
    "1. Hire slow. Fire slower.\n2. Move fast. But also be deliberate.\n3. **Trust.**\n4. Your culture is your product.\n5. What got you here won't get you there. But also, it will.",
]

SWEEPING_CLAIMS = [
    "In 2026, every B2B SaaS company will be an AI company. The ones that aren't, won't exist.",
    "Distribution beats product. Always has. Always will.",
    "Your moat is your founding story.",
    "The future of work is not remote. It's not in-person. It's intentional.",
    "Founders: if you're not building in public, you're not building.",
    "The next decade belongs to the operators.",
    "Product-market fit is a feeling. If you're asking, you don't have it.",
]

HUMBLE_BRAGS = [
    "(My mentor told me this. I didn't believe her at the time. I do now.)",
    "(I learnt this lesson the hard way during our Series A.)",
    "(A founder I advise put it best last week over coffee in Soho.)",
    "(My 6-year-old said this to me. Kids really do see things we don't.)",
    "(An Uber driver in Lisbon said this. I haven't stopped thinking about it.)",
    "(I shared this on stage last month. The room went quiet.)",
]

ENGAGEMENT_BAIT = [
    "Agree? 👇",
    "What did I miss?",
    "Tag someone who needs to read this.",
    "Repost ♻️ if this resonated.",
    "Disagree? Let's chat in the comments.",
    "Curious what others think. 🤔",
]

HASHTAGS = [
    "#Leadership",
    "#Growth",
    "#Mindset",
    "#B2B",
    "#SaaS",
    "#AI",
    "#FutureOfWork",
    "#BuildInPublic",
    "#Founders",
    "#PLG",
    "#GTM",
    "#DeveloperRelations",
    "#FractionalCOO",
    "#Resilience",
    "#Vulnerability",
    "#Authenticity",
    "#ThisChangedMyLife",
    "#MondayMotivation",
    "#ThoughtLeadership",
]


# --- Core -------------------------------------------------------------------


def waffleify(prompt: str, intensity: int = 8, seed: int | None = None) -> str:
    """Inflate `prompt` into LinkedIn thought leadership.

    Intensity scales the number of sections and the proportion of unhinged
    content. 1 = restrained. 11 = airport lounge founder.
    """
    rng = random.Random(seed)
    intensity = max(1, min(11, intensity))

    # Lift a noun from the prompt to weave through the post. Cheap and
    # cheerful — pick the longest word, which is usually the meaningful one.
    words = [w.strip(".,!?:;") for w in prompt.split() if w.strip(".,!?:;")]
    subject = max(words, key=len) if words else "thing"

    parts: list[str] = []

    # Hook
    parts.append(rng.choice(OPENERS))

    # Setup — three sentences on their own lines for ✨ visual impact ✨
    parts.append(
        f"\nLast Tuesday, someone on my team asked me to **{prompt.strip()}**."
        f"\n\nIt sounded simple."
        f"\n\nIt was not."
    )

    # Bridge into the list
    parts.append("\n" + rng.choice(BRIDGES))

    # The numbered list
    template = rng.choice(INSIGHTS_TEMPLATES)
    parts.append("\n" + template.format(x=subject))

    # Sweeping claim
    claim_count = max(1, intensity // 4)
    for claim in rng.sample(SWEEPING_CLAIMS, k=min(claim_count, len(SWEEPING_CLAIMS))):
        parts.append(f"\n{claim}")

    # Humble brag (intensity 5+)
    if intensity >= 5:
        parts.append("\n" + rng.choice(HUMBLE_BRAGS))

    # Engagement bait
    parts.append("\n" + rng.choice(ENGAGEMENT_BAIT))

    # Hashtag salad — count scales with intensity
    n_tags = min(len(HASHTAGS), 4 + intensity)
    tags = rng.sample(HASHTAGS, k=n_tags)
    # Always one screaming hashtag for that founder energy
    if intensity >= 8:
        tags.append("#THISCHANGEDMYLIFE")
    parts.append("\n" + " ".join(tags))

    return "\n".join(parts)


# --- CLI --------------------------------------------------------------------


def main() -> int:
    p = argparse.ArgumentParser(
        description="Inflate a prompt into LinkedIn-grade thought leadership.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
            intensity scale:
              1  — LinkedIn post by someone who still has a soul
              5  — middle manager who just discovered Notion
              8  — founder posting from the airport lounge (default)
              11 — recently exited, "now angel investing & advising"
        """),
    )
    p.add_argument("prompt", nargs="?", help="prompt to inflate")
    p.add_argument("--intensity", type=int, default=8, help="1-11 (default: 8)")
    p.add_argument("--seed", type=int, default=None, help="for reproducible waffle")
    p.add_argument("--stdin", action="store_true", help="read prompt from stdin")
    args = p.parse_args()

    if args.stdin:
        prompt = sys.stdin.read().strip()
    elif args.prompt:
        prompt = args.prompt
    else:
        p.error("provide a prompt or use --stdin")
        return 2

    print(waffleify(prompt, intensity=args.intensity, seed=args.seed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
