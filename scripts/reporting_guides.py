"""Editorial selections keyed by permanent article ID, independent of headline edits."""
from html import escape
import json
from pathlib import Path

GUIDES = (
    {
        "slug": "campus-politics", "short": "Campus politics",
        "title": "Campus politics in Bangladesh",
        "description": "Who protects students when political groups control campus life? These reports trace disciplinary decisions, student leadership and violence at public universities.",
        "ids": ("bdc54409bf18e356a06a", "b5a59a00115f8b165578", "40814ea8c277711c587d"),
    },
    {
        "slug": "investigations", "short": "Investigations",
        "title": "Investigations and public spending",
        "description": "Follow public money through Bangladesh’s education system, from university accounts and research grants to the national literacy drive.",
        "ids": ("66874c40c7d706000ea0", "c0d9d088aa3fdb76cc3d", "a60ed1e2de97d20b1510"),
    },
    {
        "slug": "human-rights", "short": "Human rights",
        "title": "Human rights in Bangladesh",
        "description": "What happens when people seek protection or recognition? Reporting on identity documents, Indigenous rights and the handling of harassment complaints.",
        "ids": ("abb5e865ffeba904c19c", "4d0b85be00e8ab566d7b", "b8ede188d4e442e6eb51"),
    },
)

NOTES = {
    "783ca75fcc3d4f84bf65": "In Thakurgaon and Nilphamari, the shortage of school libraries offers one measure of what children have to read beyond their textbooks.",
    "40069ff0c986fe10eeb5": "More than half of government primary schools lacked a headteacher at the time of this report. Unfilled assistant teaching posts compounded the challenge of keeping classes running.",
    "c0d9d088aa3fdb76cc3d": "After 34 years of literacy programmes, nearly one in five Bangladeshis aged seven or older remained illiterate. The gap raises a question for the next budget. How will officials measure what people learn?",
    "40814ea8c277711c587d": "Who gets to lead a campus committee? The appointments at three universities show how past expulsions from the student organisation could coexist with a return to leadership.",
    "b5a59a00115f8b165578": "At Rajshahi University, the safety of students and the safety of the journalists documenting attacks are closely linked. Both depend on how the university responds to violence.",
    "bdc54409bf18e356a06a": "The assault on Sohan Molla gives this analysis its starting point. It examines how political labels can change while the practice of using them to justify violence persists.",
    "a60ed1e2de97d20b1510": "A review of Jagannath University’s revised budget brought financial irregularities to light. The case shows how a routine budget review can expose gaps in oversight.",
    "66874c40c7d706000ea0": "The allegations at Khulna University of Engineering and Technology concern both research funds and appointments. Each raises a question about who could review a vice-chancellor’s decisions.",
    "abb5e865ffeba904c19c": "Alpona Khatun’s experience illustrates a dilemma for people born on the streets. How do you prove who you are when you have neither a birth certificate nor a national identity card?",
    "4d0b85be00e8ab566d7b": "The removal of artwork featuring the word “adivasi” from textbooks brought Indigenous rights into the debate over who gets to shape the national curriculum.",
    "b8ede188d4e442e6eb51": "The two-year timeline at Jagannath University puts the handling of a harassment complaint under scrutiny, including what protection was available to the student who came forward.",
}

STYLE = """<style id="reporting-guides">
.guide-links{display:flex;flex-wrap:wrap;gap:.6rem 1.2rem;padding:1rem 0;
 border-block:1px solid #8886;margin:0 0 1.6rem;font:600 15px/1.5 system-ui,sans-serif}
.guide-links a,.guide-note a,.topicintro .topiccount a{color:inherit;text-decoration:underline;
 text-underline-offset:4px;text-decoration-thickness:1px}
.guide-note{box-sizing:border-box;width:min(680px,89%);margin:2rem auto;padding:1.4rem 0;
 border-block:1px solid #8886;text-align:left}
.guide-note p{font:normal 19px/1.55 Georgia,serif;margin:.7rem 0 1rem}
.guide-note a{font:600 15px/1.5 system-ui,sans-serif}
</style>"""


def insert(page, marker, fragment, *, before=False):
    source = page.read_text(encoding="utf-8")
    if 'id="reporting-guides"' in source:
        return
    pos = source.index(marker, source.index('<main id="main">'))
    if not before:
        pos += len(marker)
    source = source[:pos] + fragment + source[pos:]
    page.write_text(source.replace("</head>", STYLE + "</head>", 1), encoding="utf-8")


def apply(dist):
    records = json.loads((dist / "data/index.json").read_text(encoding="utf-8"))["articles"]
    topics = {"education": "Education"}
    selected = {}
    for guide in GUIDES:
        slug = guide["slug"]
        if (dist / slug / "index.html").exists():
            topics[slug] = guide["short"]
            selected.update(dict.fromkeys(guide["ids"], slug))

    for section in ("about", "reporting", *topics):
        links = "".join(f'<a href="/{slug}/">{label}</a>'
                        for slug, label in topics.items() if slug != section)
        nav = f'<nav class="guide-links" aria-label="Reporting topics">{links}</nav>'
        page = dist / section / "index.html"
        if section == "about":
            source = page.read_text(encoding="utf-8")
            page.write_text(source.replace("<h1>About Arafat</h1>", "<h1>About Arafat Rahaman</h1>"),
                            encoding="utf-8")
        insert(page, "</header>", nav)

    for record in records:
        key = record.get("id")
        if key not in NOTES or record.get("credit_type") != "byline":
            continue
        slug = selected.get(key, "education")
        note = ('<aside class="guide-note" aria-label="Reporting context">'
                '<span class="eyebrow">Reporting context</span>'
                f'<p>{escape(NOTES[key])}</p><a href="/{slug}/">More on {topics[slug].lower()} →</a></aside>')
        insert(dist / record["local_url"] / "index.html",
               '<section class="portfolio-related"', note, before=True)


if __name__ == "__main__":
    apply(Path(__file__).resolve().parents[1] / "dist")
