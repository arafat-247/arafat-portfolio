"""Build author collections after the reporting guides and check public story credits."""
import json
import re
from html import escape
from pathlib import Path

import seo_postprocess as seo

DIST = seo.DIST
BASE = seo.SITE_BASE
PERSON = BASE + "/about/#person"
NAME = "Arafat Rahaman"
PROFILE = {"@type": "Person", "@id": PERSON, "name": NAME, "url": BASE + "/about/"}
LINK = '<a href="/about/" rel="author">Arafat Rahaman</a>'
CONTRIBUTOR_LINK = '<a href="/about/">Arafat Rahaman</a>'
CREDIT = re.compile(r'(<div class="byline">.*?</picture><div>)(.*?)(<span class="meta">)', re.S)
STYLE = """<style>
.author-list{list-style:none;padding:0;margin:1.5rem 0}
.author-list li,.field-note{padding:1.3rem 0;border-top:1px solid #8887;overflow-wrap:anywhere}
.author-list h2,.field-note summary{font:700 clamp(19px,2vw,26px)/1.27 Georgia,serif;
 letter-spacing:normal;margin:.5rem 0;text-transform:none}
.author-list p,.field-note p{font:400 16px/1.55 system-ui,sans-serif;margin:.5rem 0}
.author-list a,.field-note a,.author-path a{color:inherit;text-decoration:underline;text-underline-offset:3px}
.author-path{display:flex;flex-wrap:wrap;gap:.65rem 1.2rem;font:600 15px/1.5 system-ui,sans-serif}
.field-note{max-width:44rem;margin:1.25rem 0;border-bottom:1px solid #8887}
.field-note summary{cursor:pointer}
</style>"""
PATHS = {"about": "Biography", "research": "Research", "recognition": "Recognition", "thoughts": "Thoughts"}


def nav(current):
    links = "".join(f'<a href="/{slug}/">{label}</a>' for slug, label in PATHS.items() if slug != current)
    return f'<nav class="author-path" aria-label="More from Arafat Rahaman">{links}</nav>'


def schema(data):
    payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    return f'<script type="application/ld+json">{payload}</script>'


def collection(slug, title, description, rows, items, extra=""):
    url = f"{BASE}/{slug}/"
    source = (DIST / "education/index.html").read_text()
    source = seo.set_topic_metadata(source, dict(title=title, description=description), url)
    for key in ("og:title", "twitter:title"):
        source = seo.replace_meta_content(source, key, title + " — " + NAME, prop=key.startswith("og"))
    content = ('<main id="main"><section class="page topicpage"><header class="pageintro topicintro">'
               f'<div><span class="eyebrow">{NAME}</span><h1>{title}</h1><p>{description}</p></div>'
               f'</header>{nav(slug)}<ol class="author-list">{"".join(rows)}</ol>{extra}</section></main>')
    source = seo.MAIN.sub(lambda _: content, source, count=1)
    data = {"@context": "https://schema.org", "@type": "CollectionPage", "url": url,
            "name": title, "about": PROFILE, "description": description,
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
                {"@type": "ListItem", "position": i, "item": item} for i, item in enumerate(items, 1)]}}
    source = seo.JSON_LD.sub("", source).replace("</head>", STYLE + schema(data) + "</head>", 1)
    target = DIST / slug / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(source)


def build_collections(settings, about):
    papers = json.loads(next(m[2] for m in seo.JSON_LD.finditer(about) if 'id="research-schema"' in m[1]))["@graph"]
    rows = []
    for paper in papers:
        names = ", ".join(escape(a["name"]) for a in paper["author"])
        rows.append(f'<li><span class="eyebrow">{escape(paper["creativeWorkStatus"])} · {escape(paper["datePublished"])}</span>'
                    f'<h2>{escape(paper["name"])}</h2><p>{names}</p>'
                    f'<p><a href="{escape(paper["url"])}">DOI {escape(paper["identifier"]["value"])}</a></p></li>')
    collection("research", "Research and publications",
               "Arafat Rahaman’s preprints on education in Bangladesh and trust in the press. Each DOI links to the research record.",
               rows, papers, f'<p class="author-path"><a rel="me" href="{escape(settings["social"]["orcid"])}">View ORCID profile</a>'
               '<a href="/education/">Education reporting</a></p>')
    awards = settings["recognition"]
    rows = [f'<li><span class="eyebrow">{escape(str(a["year"]))}</span><h2>{escape(a["title"])}</h2>'
            f'<p>{escape(a["organisation"])}</p></li>' for a in awards]
    collection("recognition", "Awards and fellowships",
               "Recognition for Arafat Rahaman’s journalism and photography, including fellowships in investigative reporting and road safety.",
               rows, [{"@type": "Thing", "name": a["title"], "description": f'{a["organisation"]}, {a["year"]}'} for a in awards],
               '<p class="author-path"><a href="/photography/">Photography</a><a href="/reporting/">Reporting</a></p>')
    seo.add_topic_urls_to_sitemap([BASE + "/research/", BASE + "/recognition/"])


def credit_story(source, record):
    contributor = record["credit_type"] == "contribution"
    profile_link = CONTRIBUTOR_LINK if contributor else LINK

    def annotate(match):
        data = json.loads(match[2])
        if data.get("@type") != "Article":
            return match[0]
        if contributor:
            data["contributor"] = PROFILE
        else:
            for author in data["author"]:
                if author.get("@id") == PERSON:
                    author["jobTitle"] = "Journalist"
                    author["image"] = BASE + "/assets/portraits/byline.webp"
        return schema(data)
    source = seo.JSON_LD.sub(annotate, source)
    def link(match):
        text = match[2]
        if profile_link not in text:
            text = text.replace(NAME, profile_link, 1)
        return match[1] + text + match[3]
    return CREDIT.sub(link, source, count=1)


def check_story(source, record):
    url = BASE + "/" + record["local_url"]
    data = [json.loads(m[2]) for m in seo.JSON_LD.finditer(source)]
    role = "contributor" if record["credit_type"] == "contribution" else "author"
    profile_link = CONTRIBUTOR_LINK if role == "contributor" else LINK
    articles = [d for d in data if d.get("@type") == "Article"]
    credit = CREDIT.search(source)
    if (len(articles) != 1 or not credit or profile_link not in credit[2]
            or not any(a.get("@id") == PERSON for a in as_list(articles[0].get(role)))
            or seo.CANONICAL.findall(source) != [url] or 'content="noindex' in source
            or not seo.TITLE_TAG.search(source) or not seo.META_DESCRIPTION.search(source)):
        raise ValueError(f"Check {role} and search metadata on {url}")


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def update_about(settings, source):
    portrait = BASE + "/" + settings["portrait"]
    def image(match):
        data = json.loads(match[2])
        if data.get("@type") != "ProfilePage":
            return match[0]
        data["primaryImageOfPage"] = {"@type": "ImageObject", "contentUrl": portrait,
                                      "caption": "Arafat Rahaman, journalist at The Daily Star",
                                      "about": {"@id": PERSON}}
        return schema(data)
    source = seo.JSON_LD.sub(image, source)
    source = source.replace(f'alt="{NAME}" decoding="async"></figure><div class="biocopy">',
                            f'alt="{NAME}, journalist at The Daily Star" decoding="async"></figure><div class="biocopy">')
    source = source.replace("Public-interest journalism shaped by field reporting, evidence and accountability.",
                            "Arafat Rahaman is a Bangladeshi journalist covering education and public accountability for The Daily Star.")
    source = source.replace("Arafat Rahaman is a staff reporter at The Daily Star. Since 2017, he has reported on education, governance, youth, social justice and civic life from Dhaka and Rajshahi.",
                            "Since 2017, Arafat has reported from Dhaka and Rajshahi. As a staff reporter at The Daily Star, he follows public spending decisions into classrooms and university campuses.")
    source = source.replace('<section class="coverage">', nav("about") + '<section class="coverage">', 1)
    for slug, heading in (("research", "Academic research"), ("recognition", "Awards & fellowships")):
        source = source.replace(f'<h2>{heading}</h2>', f'<h2><a href="/{slug}/">{heading} →</a></h2>', 1)
    return source.replace("</head>", STYLE + "</head>", 1)


def field_note():
    path = DIST / "thoughts/index.html"
    story = "stories/the-cost-of-unfinished-schools/"
    if not (DIST / story / "index.html").is_file():
        return
    source = path.read_text()
    note = f"""<aside id="school-deadlines" class="field-note"><span class="eyebrow">Reporting notebook</span>
<details open><summary>What a school deadline means to a student</summary>
<p>A project can get four extensions. A child gets one year in class six.</p>
<p>Two projects promised 19 government schools across eight districts. When the story ran, only two were open. A student ready for class six in 2020 could have finished class ten before the promised school opened.</p>
<p>Each time the budget gets revised, another figure deserves a place beside the cost. How many students have already finished school while waiting for a seat?</p>
<p><a href="/{story}">Read the reporting behind this note →</a></p></details></aside>"""
    source = source.replace('<button class="filtertoggle"', note + '<button class="filtertoggle"', 1)
    path.write_text(source.replace("</head>", STYLE + "</head>", 1))
    report = DIST / story / "index.html"
    report.write_text(report.read_text().replace('<section class="portfolio-related"',
                      '<p style="text-align:center"><a href="/thoughts/#school-deadlines">Read the field note on school deadlines →</a></p><section class="portfolio-related"', 1))


def main():
    settings = json.loads((seo.ROOT / "content/settings.json").read_text())
    about = DIST / "about/index.html"
    source = about.read_text()
    build_collections(settings, source)
    about.write_text(update_about(settings, source))
    projects = DIST / "beyond-the-newsroom/index.html"
    if projects.is_file():
        projects.write_text(projects.read_text().replace(
            '<h2 id="pj-research">Academic research</h2>',
            '<h2 id="pj-research"><a href="/research/">Academic research →</a></h2>', 1))
    field_note()
    records = seo.load_index_records()
    sitemap = (DIST / "sitemap.xml").read_text()
    for record in records:
        path = DIST / record["local_url"] / "index.html"
        source = credit_story(path.read_text(), record)
        check_story(source, record)
        if f'<loc>{BASE}/{record["local_url"]}</loc>' not in sitemap:
            raise ValueError(f"Missing story from sitemap: {path}")
        path.write_text(source)
    print(f"Author pages built and {len(records)} story credits and search records checked.")


if __name__ == "__main__":
    main()
