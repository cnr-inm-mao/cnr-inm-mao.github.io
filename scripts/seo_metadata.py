"""Page-specific search metadata for MAO's MkDocs site.

Only facts supported by the published pages or their linked scholarly records
are represented. No network calls are made during the build.
"""
import re
from html import unescape
from urllib.parse import urljoin

BASE = "https://cnr-inm-mao.github.io/"
ORG = BASE + "#organization"
SITE = BASE + "#website"
ANDREA = "https://aserani.github.io/#person"
GROUP_DESCRIPTION = (
    "Research group at CNR-INM developing computational engineering design "
    "methods, simulation-based optimization, dimensionality reduction, "
    "scientific machine learning and reproducible research software."
)

# Keys follow MkDocs source paths, not the deployed directory URLs.
DESCRIPTIONS = {
    "index.md": GROUP_DESCRIPTION,
    "news/index.md": "News, scientific events, publications and research software releases from the CNR-INM MAO Research Group.",
    "people.md": "Meet the MAO Research Group at CNR-INM: researchers, students, visiting members, collaborators and alumni.",
    "research.md": "Research on design-space dimensionality reduction, simulation-based design optimization, multi-fidelity modeling and scientific machine learning.",
    "projects/index.md": "Research projects of the MAO Research Group in computational engineering design, marine technology and optimization.",
    "projects/biodrones.md": "BIODRONES: hydrodynamic optimization of bio-inspired underwater gliders for ocean research, funded under PRIN 2022.",
    "projects/beam.md": "BEAM: Bayesian exploration of ship hull architectures and integration of hydrodynamic performance and early-stage producibility assessment.",
    "software/index.md": "Research software for reproducible computational engineering design, including PME-toolkit and HullProd.",
    "software/pme-toolkit.md": "Open-source MATLAB and Python framework for design-space dimensionality reduction using Parametric Model Embedding and physics-aware variants.",
    "software/hullprod.md": "Open-source Python software for geometry-based ship hull producibility screening using CAD and triangulated surface curvature metrics.",
    "publications/index.md": "Scientific publications of the CNR-INM MAO Research Group, including journal articles, conference proceedings, books and chapters.",
    "publications/journal.md": "Peer-reviewed journal articles by the MAO Research Group on computational design, optimization, machine learning and marine engineering.",
    "publications/conference.md": "Conference proceedings and scientific contributions by the MAO Research Group in engineering design and computational methods.",
    "publications/books.md": "Books and book chapters from the MAO Research Group in computational engineering and related research areas.",
    "datasets/index.md": "Scientific benchmark datasets for dimensionality reduction, shape optimization, surrogate modeling and experimental time-series analysis.",
    "datasets/dr.md": "Design-space dimensionality reduction benchmarks combining parametric geometry, design variables and engineering physics.",
    "datasets/dr_glider.md": "Benchmark dataset of 16,385 bio-inspired underwater glider configurations for dimensionality reduction and hydrodynamic optimization.",
    "datasets/dr_rae2822.md": "Benchmark dataset of 16,385 RAE2822 airfoil configurations for aerodynamic shape optimization, dimensionality reduction and surrogate modeling.",
    "datasets/dr_5415.md": "DTMB 5415 hull benchmark with 9,001 configurations, design variables, hydrodynamic fields and seakeeping responses.",
    "datasets/dr_propeller.md": "Six-blade ship propeller benchmark with 16,385 configurations, parametric geometry and hydrodynamic responses for dimensionality reduction.",
    "datasets/ts.md": "Experimental time-series datasets for dynamical-system identification, data-driven modeling and marine engineering validation.",
    "datasets/ts_ck14.md": "CK14-e autonomous surface vehicle towing-tank dataset with raw and processed sensor signals, wave measurements and experimental videos.",
    "opportunities.md": "Research, student and collaboration opportunities with the MAO Research Group at CNR-INM.",
    "contact.md": "Contact the CNR-INM MAO Research Group in Rome, Italy, for research collaborations and opportunities.",
}

# DOI metadata links to the archived dataset, not to an inferred direct download.
DATASETS = {
    "datasets/dr_glider.md": ("Bio-Inspired Underwater Glider Dataset", "18936594"),
    "datasets/dr_rae2822.md": ("RAE2822 Airfoil Dataset", "18958555"),
    "datasets/dr_5415.md": ("DTMB 5415 Hull Dataset", "19222008"),
    "datasets/dr_propeller.md": ("Ship Propeller Dataset", "20207996"),
    "datasets/ts_ck14.md": ("CK14-e ASV Experimental Time-Series Dataset", "17315035"),
}
CC_BY = "https://creativecommons.org/licenses/by/4.0/"


def organization():
    return {
        "@type": "Organization", "@id": ORG,
        "name": "MAO Research Group",
        "alternateName": "CNR-INM Multidisciplinary Analysis and Optimization Research Group",
        "url": BASE, "description": GROUP_DESCRIPTION,
        "logo": BASE + "assets/logos/logo.png",
        "parentOrganization": {
            "@type": "Organization", "@id": "https://www.inm.cnr.it/#organization",
            "name": "Institute of Marine Engineering (CNR-INM)",
            "url": "https://www.inm.cnr.it/",
            "parentOrganization": {
                "@type": "Organization", "@id": "https://www.cnr.it/#organization",
                "name": "National Research Council of Italy",
                "url": "https://www.cnr.it/"
            }
        },
        "sameAs": [
            "https://github.com/cnr-inm-mao",
            "https://www.inm.cnr.it/groups/mao/",
            "https://zenodo.org/communities/cnr-inm-mao/"
        ],
    }


def clean_text(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", value)).split())


def people_from_markdown(markdown):
    """Reuse the visible roster; former members are not current members."""
    current = re.split(r"(?m)^## (?:External Collaborators|Alumni)\s*$", markdown, maxsplit=1)[0]
    people = []
    for card in re.split(r'<div class="person-card">', current)[1:]:
        name_match = re.search(r"<h3>(.*?)</h3>", card, flags=re.S)
        if not name_match:
            continue
        name = clean_text(name_match.group(1))
        role = re.search(r'<p class="person-role">(.*?)</p>', card, flags=re.S)
        links = [unescape(h) for h in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', card)
                 if h.startswith("https://") and h.rstrip("/") != "https://github.com/cnr-inm-mao"]
        orcid = next((h for h in links if h.startswith("https://orcid.org/")), None)
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        person_id = ANDREA if name == "Andrea Serani" else (orcid or BASE + "people/#" + slug)
        person = {"@type": "Person", "@id": person_id, "name": name,
                  "memberOf": {"@id": ORG}}
        if role:
            person["description"] = clean_text(role.group(1))
        if links:
            person["sameAs"] = list(dict.fromkeys(links))
        photo = re.search(r'<img\b[^>]*\bsrc="([^"]+)"', card)
        if photo:
            person["image"] = urljoin(BASE + "people/", unescape(photo.group(1)))
        if name == "Andrea Serani":
            person["url"] = "https://aserani.github.io/"
            person["sameAs"] = list(dict.fromkeys(person.get("sameAs", []) + [
                "https://www.wikidata.org/wiki/Q58209210"
            ]))
        people.append(person)
    return people


def dataset(path, url, description):
    name, record = DATASETS[path]
    doi = "10.5281/zenodo." + record
    result = {
        "@type": "Dataset", "@id": url + "#dataset",
        "name": name, "description": description, "url": url,
        "identifier": doi, "sameAs": [
            "https://doi.org/" + doi, "https://zenodo.org/records/" + record
        ],
    }
    # Explicitly documented creators and licences only.
    if path == "datasets/dr_propeller.md":
        result.update(creator=[
            {"@type": "Person", "@id": ANDREA, "name": "Andrea Serani"},
            {"@type": "Person", "name": "Stefano Gaggero"}
        ], license=CC_BY)
    elif path == "datasets/ts_ck14.md":
        result.update(creator={"@type": "Person", "name": "Giorgio Palma"},
                      license=CC_BY)
    return result


def software(path, url, description):
    pme = path == "software/pme-toolkit.md"
    name = "PME-toolkit" if pme else "HullProd"
    repo = "pme-toolkit" if pme else "hullprod"
    result = {
        "@type": "SoftwareSourceCode", "@id": url + "#software",
        "name": name, "description": description, "url": url,
        "codeRepository": "https://github.com/cnr-inm-mao/" + repo,
        "programmingLanguage": ["MATLAB", "Python"] if pme else "Python",
        "sameAs": ["https://pypi.org/project/" + repo + "/"],
    }
    if not pme:
        result["license"] = "https://opensource.org/license/bsd-3-clause"
    return result


def project(path, url, description):
    beam = path == "projects/beam.md"
    result = {
        "@type": "ResearchProject", "@id": url + "#project",
        "name": "BEAM" if beam else "BIODRONES",
        "description": description, "url": url,
        "parentOrganization": {"@id": ORG},
        "funding": {
            "@type": "Grant",
            "identifier": "N00014-26-1-2164" if beam else "20227JNM52",
            "funder": {
                "@type": "Organization",
                "name": "U.S. Office of Naval Research" if beam else
                        "Italian Ministry of University and Research"
            }
        },
    }
    if beam:
        result["alternateName"] = "Bayesian Exploration and Optimization for Hull-Form Architecture and Producibility Modeling"
    else:
        result["alternateName"] = "Biomimetic and Innovative Optimized hydrodynamic concepts of high-efficiency underwater gliding DRONES for ocean research"
        result["sameAs"] = ["https://sites.google.com/inm.cnr.it/biodrones"]
    return result


def on_page_markdown(markdown, page, config, files, **kwargs):
    path = page.file.src_uri
    # Prefer authored metadata and keep it consistent with the structured graph.
    desc = page.meta.get("description") or DESCRIPTIONS.get(path, config.site_description)
    page.meta["description"] = desc
    url = page.canonical_url or urljoin(BASE, page.url)
    heading = re.search(r"(?m)^# (.+)$", markdown)
    name = page.meta.get("title") or (clean_text(heading.group(1)) if heading else None)
    if path == "index.md":
        name = "MAO Research Group"
    name = name or page.title or config.site_name
    group = organization()
    website = {
        "@type": "WebSite", "@id": SITE, "name": "MAO Research Group",
        "url": BASE, "inLanguage": "en", "publisher": {"@id": ORG}
    }
    web_page = {
        "@type": "WebPage", "@id": url + "#webpage", "name": name,
        "description": desc, "url": url, "inLanguage": "en",
        "isPartOf": {"@id": SITE}, "publisher": {"@id": ORG}
    }
    graph = [group, website, web_page]
    if path == "index.md":
        web_page["mainEntity"] = {"@id": ORG}
    elif path == "people.md":
        persons = people_from_markdown(markdown)
        group["member"] = [{"@id": person["@id"]} for person in persons]
        web_page["@type"] = "CollectionPage"
        web_page["about"] = {"@id": ORG}
        graph.extend(persons)
    elif path in DATASETS:
        entity = dataset(path, url, desc)
        graph.append(entity)
        web_page["mainEntity"] = {"@id": entity["@id"]}
    elif path in ("software/pme-toolkit.md", "software/hullprod.md"):
        entity = software(path, url, desc)
        graph.append(entity)
        web_page["mainEntity"] = {"@id": entity["@id"]}
    elif path in ("projects/beam.md", "projects/biodrones.md"):
        entity = project(path, url, desc)
        graph.append(entity)
        web_page["mainEntity"] = {"@id": entity["@id"]}
    else:
        web_page["about"] = {"@id": ORG}
    page.meta["mao_schema"] = {"@context": "https://schema.org", "@graph": graph}
    return markdown
