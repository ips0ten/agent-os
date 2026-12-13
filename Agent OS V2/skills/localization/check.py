"""يفحص توطين AR/EN محلياً من HTML ومعجم علامة، دون شبكة أو متصفح."""

from copy import deepcopy
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample.html"
GLOSSARY = ROOT / "glossary.json"
EXPECTED_DIRECTION = {"ar": "rtl", "en": "ltr"}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class SampleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_attrs = {}
        self.sections = {}
        self.visible_text = {}
        self.bdi = []
        self.times = []
        self.captions = []
        self.anchors = []
        self.styles = []
        self.current_locale = None
        self.captures = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "html":
            self.html_attrs = attributes
        elif tag == "section" and attributes.get("data-locale"):
            self.current_locale = attributes["data-locale"]
            self.sections[self.current_locale] = attributes
            self.visible_text[self.current_locale] = ""
        elif tag in {"bdi", "time", "figcaption", "a", "style"}:
            self.captures.append(
                {
                    "kind": tag,
                    "attrs": attributes,
                    "locale": self.current_locale,
                    "text": [],
                }
            )

    def handle_data(self, data):
        if self.current_locale:
            self.visible_text[self.current_locale] += data
        for capture in self.captures:
            capture["text"].append(data)

    def handle_endtag(self, tag):
        for index in range(len(self.captures) - 1, -1, -1):
            capture = self.captures[index]
            if capture["kind"] != tag:
                continue
            self.captures.pop(index)
            text = "".join(capture["text"]).strip()
            if tag == "bdi":
                self.bdi.append(
                    {
                        "attrs": capture["attrs"],
                        "locale": capture["locale"],
                        "text": text,
                    }
                )
            elif tag == "time":
                self.times.append(
                    {
                        "attrs": capture["attrs"],
                        "locale": capture["locale"],
                        "text": text,
                    }
                )
            elif tag == "figcaption":
                self.captions.append(
                    {
                        "locale": capture["locale"],
                        "text": text,
                    }
                )
            elif tag == "a":
                self.anchors.append(
                    {
                        "attrs": capture["attrs"],
                        "locale": capture["locale"],
                        "text": text,
                    }
                )
            elif tag == "style":
                self.styles.append(text)
            break


def issue(code, detail, locale=None):
    return {"code": code, "detail": detail, "locale": locale}


def audit(html, glossary):
    parser = SampleParser()
    parser.feed(html)
    findings = []
    css = "\n".join(parser.styles)

    root_lang = parser.html_attrs.get("lang")
    expected_root_direction = EXPECTED_DIRECTION.get(root_lang)
    if not root_lang or not expected_root_direction:
        findings.append(issue("root-language-missing", "html lang is missing or unsupported"))
    elif parser.html_attrs.get("dir") != expected_root_direction:
        findings.append(
            issue(
                "semantic-direction",
                f"html lang={root_lang} requires dir={expected_root_direction}",
                root_lang,
            )
        )

    for locale, expected_direction in EXPECTED_DIRECTION.items():
        section = parser.sections.get(locale)
        if section is None:
            findings.append(issue("locale-section-missing", "section is missing", locale))
            continue
        if section.get("lang") != locale:
            findings.append(
                issue(
                    "semantic-language",
                    f"section lang must be {locale}",
                    locale,
                )
            )
        if section.get("dir") != expected_direction:
            findings.append(
                issue(
                    "semantic-direction",
                    f"section requires dir={expected_direction}",
                    locale,
                )
            )

    logical_required = (
        re.search(r"padding-inline-start\s*:\s*[^;}]+", css),
        re.search(r"text-align\s*:\s*start\b", css),
        re.search(r"unicode-bidi\s*:\s*isolate\b", css),
    )
    if not all(logical_required):
        findings.append(
            issue(
                "logical-css-missing",
                "expected inline padding, start alignment, and bidi isolation",
            )
        )
    if re.search(r"\b(?:margin|padding)-(?:left|right)\s*:", css) or re.search(
        r"text-align\s*:\s*(?:left|right)\b", css
    ):
        findings.append(
            issue("physical-css-property", "physical left/right CSS property found")
        )

    for locale in EXPECTED_DIRECTION:
        locale_bdi = [item for item in parser.bdi if item["locale"] == locale]
        digit_runs = [item for item in locale_bdi if re.search(r"\d", item["text"])]
        url_runs = [
            item
            for item in locale_bdi
            if re.search(r"https?://", item["text"])
        ]
        if not digit_runs or not url_runs:
            findings.append(
                issue("mixed-value-missing", "number or URL is not isolated", locale)
            )
        for item in digit_runs + url_runs:
            if item["attrs"].get("dir") != "auto":
                findings.append(
                    issue(
                        "mixed-text-not-isolated",
                        "bdi needs dir=auto for mixed content",
                        locale,
                    )
                )

        locale_times = [item for item in parser.times if item["locale"] == locale]
        if not locale_times:
            findings.append(issue("date-missing", "no time element", locale))
        for item in locale_times:
            value = item["attrs"].get("datetime", "")
            try:
                date.fromisoformat(value)
            except ValueError:
                findings.append(
                    issue("date-invalid", f"invalid ISO date: {value}", locale)
                )
                continue
            if value not in item["text"]:
                findings.append(
                    issue(
                        "date-display-mismatch",
                        f"display does not contain {value}",
                        locale,
                    )
                )

        locale_links = [
            item
            for item in parser.anchors
            if item["locale"] == locale
            and item["attrs"].get("href", "").startswith(("http://", "https://"))
        ]
        if not locale_links:
            findings.append(issue("external-link-missing", "no HTTP(S) link", locale))
        if not any(
            item["attrs"].get("dir") == "auto"
            and "http" in item["text"]
            for item in locale_bdi
        ):
            findings.append(
                issue("link-label-not-isolated", "URL label is not bdi dir=auto", locale)
            )

        locale_captions = [
            item for item in parser.captions if item["locale"] == locale
        ]
        if not any(item["text"] for item in locale_captions):
            findings.append(issue("caption-missing", "caption text is missing", locale))

    if len(glossary) != 5:
        findings.append(
            issue("glossary-incomplete", f"expected 5 terms, found {len(glossary)}")
        )
    for language in EXPECTED_DIRECTION:
        if language not in parser.visible_text:
            continue
        visible = parser.visible_text[language].casefold()
        for entry in glossary:
            term = entry.get(language, "").strip()
            if not term:
                findings.append(
                    issue("glossary-term-empty", "term is empty", language)
                )
            elif term.casefold() not in visible:
                findings.append(
                    issue(
                        "glossary-term-missing",
                        f"term is not used consistently: {term}",
                        language,
                    )
                )

    target_rule = re.search(r"\.target\s*\{([^}]*)\}", css)
    if not target_rule or not all(
        re.search(pattern, target_rule.group(1))
        for pattern in (
            r"min-inline-size\s*:\s*24px\b",
            r"min-block-size\s*:\s*24px\b",
        )
    ):
        findings.append(
            issue("target-size-source-missing", "target rule must reserve 24x24 CSS px")
        )
    for locale in EXPECTED_DIRECTION:
        targets = [
            item
            for item in parser.anchors
            if item["locale"] == locale
            and "target" in item["attrs"].get("class", "").split()
        ]
        if not targets or not any(
            item["attrs"].get("aria-label", "").strip() for item in targets
        ):
            findings.append(
                issue("target-accessible-name-missing", "target has no name", locale)
            )

    return findings


def codes(findings):
    return {item["code"] for item in findings}


def main():
    html = SAMPLE.read_text(encoding="utf-8")
    glossary = json.loads(GLOSSARY.read_text(encoding="utf-8"))
    baseline = audit(html, glossary)
    require(not baseline, f"unexpected baseline findings: {baseline}")

    wrong_direction = html.replace(
        '<html lang="ar" dir="rtl">', '<html lang="ar" dir="ltr">', 1
    )
    require(
        "semantic-direction" in codes(audit(wrong_direction, glossary)),
        "wrong semantic direction was not detected",
    )

    physical_css = html.replace("padding-inline-start: 1rem", "padding-left: 1rem", 1)
    require(
        "physical-css-property" in codes(audit(physical_css, glossary)),
        "physical CSS property was not detected",
    )

    unisolated_bidi = html.replace(' dir="auto"', "", 1)
    require(
        "mixed-text-not-isolated" in codes(audit(unisolated_bidi, glossary)),
        "unisolated mixed text was not detected",
    )

    wrong_glossary = deepcopy(glossary)
    wrong_glossary[4]["en"] = "ticket"
    require(
        "glossary-term-missing" in codes(audit(html, wrong_glossary)),
        "glossary mismatch was not detected",
    )

    missing_caption = html.replace(
        "<figcaption>Registration walkthrough</figcaption>", "", 1
    )
    require(
        "caption-missing" in codes(audit(missing_caption, glossary)),
        "missing caption was not detected",
    )

    invalid_date = html.replace("2027-01-14", "2027-02-30")
    require(
        "date-invalid" in codes(audit(invalid_date, glossary)),
        "invalid date was not detected",
    )

    missing_target_size = html.replace("min-inline-size: 24px; ", "", 1)
    require(
        "target-size-source-missing" in codes(audit(missing_target_size, glossary)),
        "missing 24x24 target source rule was not detected",
    )

    print(
        "PASS: AR/EN component; semantic direction, logical CSS, BiDi, "
        "number/date/link, 5-term glossary, captions, and 24x24 target; "
        "7 negative controls detected"
    )


if __name__ == "__main__":
    main()
