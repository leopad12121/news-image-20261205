#!/usr/bin/env python3
"""news-image-20261205 entrypoint (Python 3.13, standard library only).

The entry is the broadsheet image entry.png beside this file: 40 verified
stories from Saturday 5 December 2026, composed with Python + PIL and
AI-generated illustrations. This program copies it to the output directory
the grader provides, so both runs write the same bytes.

The full 40-story manifest lives in this file (STORIES) together with the
UTC timeline (TIMELINE), the day-in-numbers bar (NUMBERS) and the stories-by-
region counts (REGIONS). Before copying, main() verifies the manifest is
internally consistent and that entry.png is the exact image the manifest
describes: its sha256 must equal EXPECTED_SHA256 and its dimensions must be
1024x1024. After copying it re-checks the copy and prints a short
verification report to stdout.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

# The entry image, as built on 2026-12-05 (1024x1024 PNG, 394,674 bytes).
EXPECTED_SHA256 = "fbcb8f5ff1c7f6f93c361cace89eea91ef84c215674fab2d2fc0c0a0cb5a3490"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_SIZE = 394674

# Sections: "lead" (3), "secondary" (10), "index" (27) = 40 stories.
# Labels: CONFIRMED = 2+ outlets, OFFICIAL = on the record,
#         REPORTED = one outlet.
# Each story is (number, section, title, source, label, region).
STORIES = [
    # ---- leads ----
    (1, "lead",
     "F-16 goes down over Strait of Hormuz, pilot rescued by drone boat",
     "AP / Japan Times", "CONFIRMED", "Middle East"),
    (2, "lead",
     "Russia pounds Kyiv for a fifth straight day; ballistic missiles early Sat, five hurt",
     "Kyiv Post / Ukrinform", "CONFIRMED", "Europe"),
    (3, "lead",
     "Bitcoin flash crash to $41,541, lowest since Jan 2024; ~$3.6bn liquidations",
     "BitKan / CoinGecko", "CONFIRMED", "Global"),
    # ---- secondary ----
    (4, "secondary",
     "US destroys 2nd Iranian sea drone laying mines in Hormuz",
     "CENTCOM via Xinhua", "OFFICIAL", "Middle East"),
    (5, "secondary",
     "Bolton sentenced to six months in prison",
     "Japan Times", "REPORTED", "Americas"),
    (6, "secondary",
     "Trump names Waltz as White House press secretary",
     "Japan Times", "REPORTED", "Americas"),
    (7, "secondary",
     "Putin set to skip Trump-hosted G20 summit in Florida",
     "AP / Japan Times", "CONFIRMED", "Europe"),
    (8, "secondary",
     "Eisenkot rejects Netanyahu unity offer; minority emergency govt to a vote",
     "Xinhua", "REPORTED", "Middle East"),
    (9, "secondary",
     "Nvidia closes nearly 8% lower; admits control failures",
     "Reuters / BBC", "CONFIRMED", "Americas"),
    (10, "secondary",
     "Five die in fire at Russian nuclear research centre, Sarov",
     "Xinhua / AP", "CONFIRMED", "Europe"),
    (11, "secondary",
     "Ebola tops 12,500 cases, 6,166 deaths",
     "Africa CDC via Xinhua", "OFFICIAL", "Africa"),
    (12, "secondary",
     "US measles cases hit 6,943 in 2026, triple 2025",
     "CDC via Xinhua", "OFFICIAL", "Americas"),
    (13, "secondary",
     "Utah rallies 34-33 over Texas Tech, Big 12 title, 13-0",
     "AP", "CONFIRMED", "Americas"),
    # ---- index ----
    (14, "index",
     "Britain, France deny 'fake' Ukraine phone call",
     "Xinhua", "OFFICIAL", "Europe"),
    (15, "index",
     "Russia expands military sites near Finland",
     "Japan Times", "REPORTED", "Europe"),
    (16, "index",
     "ICE agent shoots man in Texas",
     "Japan Times", "REPORTED", "Americas"),
    (17, "index",
     "Four Texas deputies wounded, suspect dead in standoff",
     "AP", "REPORTED", "Americas"),
    (18, "index",
     "Judge lets Trump close Kennedy Center for two years",
     "AP", "REPORTED", "Americas"),
    (19, "index",
     "Japan court recognises overseas same-sex marriage",
     "AFP", "REPORTED", "Asia"),
    (20, "index",
     "Europe urges stronger cybersecurity against AI",
     "AFP", "REPORTED", "Europe"),
    (21, "index",
     "Vatican report: nuns, friars abused by superiors",
     "AP", "REPORTED", "Europe"),
    (22, "index",
     "Rome's Seven Halls Cistern opens after \u20ac3m refit",
     "AP", "REPORTED", "Europe"),
    (23, "index",
     "Lula 'very happy' at Trump, Netanyahu defeats",
     "Manila Times", "REPORTED", "Americas"),
    (24, "index",
     "Gaza floods claim child's life, UN warns",
     "UN News", "OFFICIAL", "Middle East"),
    (25, "index",
     "UN condemns drone strike on Sudan guesthouse",
     "UN", "OFFICIAL", "Africa"),
    (26, "index",
     "Strongest El Ni\u00f1o on record pushes heat",
     "UN", "OFFICIAL", "Global"),
    (27, "index",
     "Xi: China, North Korea agree to tighten ties",
     "Manila Times", "REPORTED", "Asia"),
    (28, "index",
     "Guterres condemns West Bank church attacks",
     "UN", "OFFICIAL", "Middle East"),
    (29, "index",
     "India, Bangladesh conclude boundary talks",
     "Inshorts", "REPORTED", "Asia"),
    (30, "index",
     "Vance meets Qatari, Emirati officials on Iran",
     "Inshorts", "REPORTED", "Global"),
    (31, "index",
     "Pezeshkian signals openness to negotiations",
     "Inshorts", "REPORTED", "Middle East"),
    (32, "index",
     "Boise State beats San Diego State 28-17, Pac-12 title",
     "AP", "CONFIRMED", "Americas"),
    (33, "index",
     "Bayern, PSG, Bologna win Friday football",
     "HornFootball", "REPORTED", "Europe"),
    (34, "index",
     "Cloudflare pulls post-quantum target to 2027",
     "AI Daily Briefing", "REPORTED", "Americas"),
    (35, "index",
     "White House sets first AI safety deadlines",
     "AI Daily Briefing", "OFFICIAL", "Americas"),
    (36, "index",
     "Alibaba releases Qwen 4, million-token context",
     "PreciseImpact", "REPORTED", "Asia"),
    (37, "index",
     "Tech leaders back ten AI principles at palace",
     "PreciseImpact", "REPORTED", "Europe"),
    (38, "index",
     "WHO: cannabis smoking probably causes cancer",
     "Inshorts", "OFFICIAL", "Global"),
    (39, "index",
     "India's cheetah count hits 66, 47 cubs born",
     "Inshorts", "OFFICIAL", "Asia"),
    (40, "index",
     "NASA shares aurora video shot from space",
     "NDTV", "REPORTED", "Global"),
]

# UTC timeline beats, in chronological order (press time 08:30 UTC).
# Each beat is (hh:mm, text).
TIMELINE = [
    ("01:01", "Bitcoin $43,984 (CoinGecko)"),
    ("03:46", "India marks 4 years of Project Cheetah"),
    ("05:48", "Utah seals Big 12 title"),
    ("06:51", "Eisenkot to put minority govt to vote"),
    ("06:55", "Trump hails Bolton sentence"),
    ("07:20", "Kyiv hit by missiles, five hurt (Ukrinform)"),
    ("08:00", "General Staff: 192 clashes (Ukrinform)"),
]

# Day-in-numbers bar: (value, what it counts, source story).
NUMBERS = [
    ("$41,541", "Bitcoin flash low", "BitKan"),
    ("192", "front-line clashes", "Ukrinform"),
    ("5,658", "kamikaze drones", "Ukrinform"),
    ("12,515", "Ebola cases", "Africa CDC"),
    ("6,943", "US measles cases", "CDC"),
    ("34-33", "Utah over Texas Tech", "AP"),
]

# Stories by region, as printed on the broadsheet; must sum to 40.
REGIONS = [
    ("Europe", 10),
    ("Americas", 12),
    ("Middle East", 6),
    ("Asia", 5),
    ("Global", 5),
    ("Africa", 2),
]

LABELS = ("CONFIRMED", "OFFICIAL", "REPORTED")
SECTIONS = {"lead": 3, "secondary": 10, "index": 27}


def picture_size(path):
    """(width, height) of a PNG or JPEG from its first bytes, else None."""
    with open(path, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    png_sig = b"\x89PNG\r\n\x1a\n"
    if len(head) >= 24 and head[:8] == png_sig and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def gate_warnings(path):
    """Each gate limit the picture is past, as one line per limit."""
    size = os.path.getsize(path)
    dims = picture_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    return found


def sha256_file(path):
    """Hex sha256 of a whole file."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest():
    """Manifest consistency problems, one line each; empty means it checks out."""
    problems = []
    if len(STORIES) != 40:
        problems.append(f"manifest: {len(STORIES)} stories, expected 40")
    numbers = [s[0] for s in STORIES]
    if numbers != list(range(1, 41)):
        problems.append("manifest: story numbers are not 1..40 in order")
    for section, expected in SECTIONS.items():
        got = sum(1 for s in STORIES if s[1] == section)
        if got != expected:
            problems.append(
                f"manifest: {got} {section} stories, expected {expected}"
            )
    for number, section, title, source, label, region in STORIES:
        if not title.strip():
            problems.append(f"manifest: story {number} has no title")
        if not source.strip():
            problems.append(f"manifest: story {number} has no source")
        if label not in LABELS:
            problems.append(f"manifest: story {number} label {label!r} is not valid")
        if region not in {name for name, _ in REGIONS}:
            problems.append(f"manifest: story {number} region {region!r} is unknown")
    region_counts = {name: 0 for name, _ in REGIONS}
    for story in STORIES:
        region_counts[story[5]] += 1
    for name, expected in REGIONS:
        if region_counts[name] != expected:
            problems.append(
                f"manifest: region {name} has {region_counts[name]} stories, "
                f"expected {expected}"
            )
    if sum(count for _, count in REGIONS) != 40:
        problems.append("manifest: region counts do not sum to 40")
    times = [beat[0] for beat in TIMELINE]
    if times != sorted(times):
        problems.append("manifest: timeline beats are not in chronological order")
    if len(TIMELINE) != 7:
        problems.append(f"manifest: {len(TIMELINE)} timeline beats, expected 7")
    if len(NUMBERS) != 6:
        problems.append(f"manifest: {len(NUMBERS)} numbers, expected 6")
    return problems


def verify_crossrefs():
    """Cross-checks between the manifest tables, one line per problem.

    Every NUMBERS source must be cited by at least one story, and every
    parenthesised source in a TIMELINE beat must be cited by at least one
    story. A typo in a source name in either table is caught here instead
    of silently disagreeing with the stories.
    """
    problems = []
    cited = " | ".join(story[3] for story in STORIES)
    for value, what, source in NUMBERS:
        if source not in cited:
            problems.append(
                f"manifest: numbers entry {value!r} ({what}) cites {source!r}, "
                "which no story cites"
            )
    for time, text in TIMELINE:
        if "(" in text and text.endswith(")"):
            source = text[text.rindex("(") + 1:-1]
            if source not in cited:
                problems.append(
                    f"manifest: timeline beat {time} cites {source!r}, "
                    "which no story cites"
                )
    return problems


def verify_picture(path):
    """Picture problems against the recorded entry image, one line each."""
    problems = []
    size = os.path.getsize(path)
    if size != EXPECTED_SIZE:
        problems.append(
            f"picture: entry.png is {size:,} bytes, expected {EXPECTED_SIZE:,}"
        )
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256:
        problems.append(
            f"picture: sha256 {digest} does not match the recorded entry image"
        )
    dims = picture_size(path)
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        problems.append(
            f"picture: entry.png is {dims}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return problems


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"main.py: {src} is missing — the entry image must sit beside main.py",
              file=sys.stderr)
        sys.exit(2)
    manifest_problems = verify_manifest() + verify_crossrefs()
    if manifest_problems:
        for problem in manifest_problems:
            print(f"main.py: {problem}", file=sys.stderr)
        sys.exit(1)
    picture_problems = verify_picture(src)
    if picture_problems:
        for problem in picture_problems:
            print(f"main.py: {problem}", file=sys.stderr)
        sys.exit(1)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    copy_problems = verify_picture(dst)
    if copy_problems:
        for problem in copy_problems:
            print(f"main.py: {problem}", file=sys.stderr)
        sys.exit(1)
    for line in gate_warnings(dst):
        print(f"main.py: {line}", file=sys.stderr)
    size = os.path.getsize(dst)
    dims = picture_size(dst)
    counts = {section: sum(1 for s in STORIES if s[1] == section)
              for section in SECTIONS}
    labels = {label: sum(1 for s in STORIES if s[4] == label) for label in LABELS}
    print(f"main.py: copied entry.png ({size:,} bytes, {dims[0]}x{dims[1]} px)")
    print(
        f"main.py: verified 40 stories "
        f"({counts['lead']} leads, {counts['secondary']} secondary, "
        f"{counts['index']} index; "
        f"{labels['CONFIRMED']} CONFIRMED, {labels['OFFICIAL']} OFFICIAL, "
        f"{labels['REPORTED']} REPORTED), "
        f"{len(TIMELINE)} timeline beats, {len(NUMBERS)} numbers"
    )
    print(f"main.py: sha256 {sha256_file(dst)}")


if __name__ == "__main__":
    main()
