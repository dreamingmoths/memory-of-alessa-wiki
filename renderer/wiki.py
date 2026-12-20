import json
import time
from urllib.request import urlopen
from document import Document, Element
from helpers import as_percent

class AlessaWiki:
    PAGES = [
        # {"id": "silent-hill-3", "name": "silent hill 3 map"},
        # {"id": "silent-hill-2", "name": "silent hill 2 map"},
        {"id": "index", "name": "progress", "template": "progress"},
        {"id": "credits", "name": "credits"}
    ]

    MATCHED_COLOR     = "#ffffff"
    UNMATCHED_COLOR   = "#000000"
    STAR_WIDTH        = 36
    STAR_LEFT_PADDING = 2

def create_nav(page_id: str) -> Element:
    nav = Element("nav")
    ol = Element("ol", class_list=["nav-list"])

    for page in AlessaWiki.PAGES:
        li = Element("li", class_list=[page_id == page["id"] and "active" or ""])

        a = Element("a", href=page["id"] == "index" and "/" or f"{page["id"]}.html")
        a.text(page["name"])
        
        li.append_child(a)
        ol.append_child(li)

    nav.append_child(ol)

    return nav

def display_progress(label: str, id: str, percent: float) -> Element:
    star_width      = AlessaWiki.STAR_WIDTH
    matched_color   = AlessaWiki.MATCHED_COLOR
    unmatched_color = AlessaWiki.UNMATCHED_COLOR
    left_offset     = AlessaWiki.STAR_LEFT_PADDING

    gradient_id = f"grad-{id}"
    if percent < 1.0:
        percent *= 100.0

    star_count = percent / 10.0

    container = Element("div", id=id, class_list=["progress-container"])

    container.append_child(Element("h3", class_list=["title"]).text(label))

    flex_container = Element("div", class_list=["star-container"])

    flex_container.append_child(Element("div", class_list=["label"]).text(as_percent(percent / 100.0)))

    svg = Element("svg", viewBox=f"0 0 {star_width * 10} {star_width}")

    svg.append_child(Element("title", indent_inner=False).text(f"{star_count:.1f} / 10 stars"))

    for i in range(10):
        fill_color = star_count - i < 1.0 and f"url(#{gradient_id})" or "#ffffff"
        star = Element(
            "use",
            href="#star",
            fill=i < star_count and fill_color or unmatched_color,
            transform=f"translate({left_offset + i * star_width}, 0)"
        )
        svg.append_child(star)

    defs = Element("defs")
    gradient = Element("linearGradient", id=gradient_id)

    t = star_count % 1.0
    gradient.append_child(Element("stop", offset=as_percent(t), stop_color=matched_color))
    gradient.append_child(Element("stop", offset=as_percent(t), stop_color=unmatched_color))

    defs.append_child(gradient)
    svg.append_child(defs)
    flex_container.append_child(svg)
    container.append_child(flex_container)

    return container

def download_json(url_string: str):
    with urlopen(url_string) as url:
        data = json.loads(url.read().decode())
    return data

def render_progress(template: Document, page_document: Document):
    sh2_progress = download_json("https://silenthillmuseum.org/SLUS_202.28.json")
    sh3_progress = download_json("https://silenthillmuseum.org/SLUS_206.22.json")

    progress_container = Element("div")

    for (name, json) in (("silent hill 2", sh2_progress), ("silent hill 3", sh3_progress)):
        measures            = json["measures"]
        matched_functions   = measures["matched_functions"]
        total_functions     = measures["total_functions"]
        fuzzy_match_percent = measures["fuzzy_match_percent"]
        total_code          = measures["total_code"]
        id                  = name.replace(" ", "-")

        progress_container.append_children(
            display_progress(f"{name} perfect functions ({matched_functions} / {total_functions})", f"{id}-perfect-functions", matched_functions / total_functions),
            display_progress(f"{name} bytes matched ({int((fuzzy_match_percent / 100.0) * float(total_code))} / {total_code})", f"{id}-fuzzy-match", fuzzy_match_percent)
        )

    page_document.replace_variable("contents", progress_container)
    template.replace_variable("main", Element().text(page_document.contents))

def main():
    template = Document("page/template.html")
    stylesheet = Document("page/style.css")

    style = Element("style").text(stylesheet.contents)

    template.replace_variable("style", style)

    for page in AlessaWiki.PAGES:
        page_id = page["id"]
        page_name = page["name"]
        page_template = "template" in page and page["template"] or page["id"]

        nav = create_nav(page_id)

        document = template.clone()

        document.replace_variable("nav", nav)

        page_document = Document(f"page/sections/{page_template}.html")

        match page_template:
            case "progress":
                render_progress(document, page_document)

            case _:
                document.replace_variable("main", Element().text(page_document.contents))

        document.write_to(f"dist/{page_id}.html")

if __name__ == "__main__":
    start = time.time()
    main()
    end = time.time()

    print(f"rendered in {end - start:.3f}s")
