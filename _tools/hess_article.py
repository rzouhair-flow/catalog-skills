"""Extract published Hess product fields from saved article HTML."""

import json
import re


def extract(root):
    def clean(node):
        return " ".join(node.text_content().split())

    product = next(
        item
        for script in root.cssselect('script[type="application/ld+json"]')
        for data in [json.loads(script.text_content())]
        for item in data.get("@graph", [data])
        if item.get("@type") == "Product"
    )
    image = product.get("image", "")
    if isinstance(image, list):
        image = next(iter(image), "")

    files = root.cssselect(".hess-pdp__files a[href]")
    primary = next(
        (
            link.get("href")
            for link in root.cssselect(".hess-pdp__raillinks a[href]")
            if re.fullmatch(r"(?:Spec sheet|[A-Z][A-Z\d-]+ spec sheet)\s*↓?", clean(link))
        ),
        "",
    )
    return {
        "name": clean(root.cssselect("h1")[0]),
        "sku": product.get("sku") or "",
        "image": image,
        "spec_sheet": primary,
        "documents": list(dict.fromkeys(link.get("href") for link in files)),
        "description": clean(root.cssselect(".hess-pdp__lede")[0]),
        "specs": specification_rows(root, clean),
    }


def specification_rows(root, clean):
    specs = []
    for section in root.cssselect(".hess-pdp__specpart"):
        label = clean(section.cssselect("summary")[0])
        values = []
        for child in section.cssselect(".hess-pdp__specbody > *"):
            text = clean(child)
            if not text:
                continue
            if text.startswith("materials. Technical specification sheets"):
                break
            if "hess-pdp__subhead" in child.classes and text[0].isalpha():
                if values:
                    specs.append([label, " ".join(values)])
                label, values = text, []
            elif label == "METOR" and re.match(
                r"^(Overall height|Base diameter|Top diameter|Weight|Base dimensions): ", text
            ):
                if values:
                    specs.append([label, " ".join(values)])
                    values = []
                specs.append(text.split(": ", 1))
            else:
                values.append(text)
        if values:
            specs.append([label, " ".join(values)])
    for row in root.cssselect(".hess-pdp__figures > div, .hess-slc__row"):
        label, value = row[:2]
        specs.append([clean(label), clean(value)])
    return specs
