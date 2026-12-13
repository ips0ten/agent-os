"""يفحص منطق تدقيق SEO على عينة محلية من خمس صفحات، دون شبكة."""

from copy import deepcopy
import json
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "audit.json"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def finding(code, url, detail):
    return {"code": code, "url": url, "detail": detail}


def redirect_result(url, redirects):
    """Return (final_url, hops). A valid mapping has exactly one hop."""
    seen = set()
    current = url
    hops = 0
    while current in redirects:
        require(current not in seen, f"redirect cycle at {current}")
        seen.add(current)
        current = redirects[current]
        hops += 1
    return current, hops


def audit(site):
    pages = site["pages"]
    redirects = site.get("redirects", {})
    robots = site.get("robots", {})
    page_urls = {page["url"] for page in pages}
    sitemap_urls = set(site.get("sitemap_urls", []))
    findings = []

    for source, target in redirects.items():
        final_url, hops = redirect_result(source, redirects)
        if hops != 1:
            findings.append(
                finding(
                    "redirect-multiple-hops",
                    source,
                    f"expected one hop, found {hops}; final={final_url}",
                )
            )
        if final_url not in page_urls:
            findings.append(
                finding(
                    "redirect-target-missing",
                    source,
                    f"redirect target is not an inventoried final page: {final_url}",
                )
            )

    inbound = {url: set() for url in page_urls}
    for page in pages:
        for linked_url in page.get("internal_links", []):
            if linked_url not in page_urls:
                findings.append(
                    finding(
                        "internal-link-target-missing",
                        page["url"],
                        linked_url,
                    )
                )
            else:
                inbound[linked_url].add(page["url"])

    for page in pages:
        url = page["url"]
        path = urlsplit(url).path
        if any(
            path.startswith(prefix)
            for prefix in robots.get("disallow", [])
            if prefix and prefix != "/"
        ):
            findings.append(
                finding(
                    "robots-blocked",
                    url,
                    f"robots disallow prefix matches {path}",
                )
            )

        canonical = page.get("canonical")
        if not canonical:
            findings.append(finding("canonical-missing", url, "no canonical URL"))
        elif canonical in redirects:
            findings.append(
                finding(
                    "canonical-redirect-conflict",
                    url,
                    f"canonical points to redirect source: {canonical}",
                )
            )
        elif canonical not in page_urls:
            findings.append(
                finding(
                    "canonical-target-missing",
                    url,
                    f"canonical target is not inventoried: {canonical}",
                )
            )

        for language, alternate_url in page.get("hreflang", {}).items():
            alternate = next(
                (candidate for candidate in pages if candidate["url"] == alternate_url),
                None,
            )
            if alternate is None:
                findings.append(
                    finding(
                        "hreflang-target-missing",
                        url,
                        f"{language} -> {alternate_url}",
                    )
                )
                continue
            reciprocal_url = alternate.get("hreflang", {}).get(page["lang"])
            if reciprocal_url != url:
                findings.append(
                    finding(
                        "hreflang-not-reciprocal",
                        url,
                        f"{language} -> {alternate_url}; expected {alternate_url} -> {url}",
                    )
                )

        if page.get("indexable", True) and not inbound[url]:
            findings.append(
                finding(
                    "orphan-page",
                    url,
                    "indexable page has no inbound internal link",
                )
            )

        if not page.get("title"):
            findings.append(finding("missing-content-title", url, "title is empty"))
        if not page.get("meta_description"):
            findings.append(
                finding("missing-meta-description", url, "meta description is empty")
            )
        if page.get("h1_count") != 1:
            findings.append(
                finding(
                    "invalid-h1-count",
                    url,
                    f"expected one h1, found {page.get('h1_count')}",
                )
            )

    for sitemap_url in sitemap_urls:
        if sitemap_url not in page_urls:
            findings.append(
                finding("sitemap-page-missing", sitemap_url, "not present in inventory")
            )

    return findings


def codes(findings):
    return {item["code"] for item in findings}


def main():
    site = json.loads(SAMPLE.read_text(encoding="utf-8"))
    require(len(site["pages"]) == 5, "sample must contain exactly five URLs")
    require(
        {page["lang"] for page in site["pages"]} == {"ar", "en"},
        "sample must contain Arabic and English URLs",
    )

    baseline = audit(site)
    require(
        codes(baseline) == {"orphan-page"},
        f"unexpected baseline findings: {baseline}",
    )
    require(
        baseline[0]["url"] == "https://example.test/ar/private-orphan/",
        "wrong orphan detected",
    )

    broken_hreflang = deepcopy(site)
    broken_hreflang["pages"][1]["hreflang"]["ar"] = (
        "https://example.test/ar/guide/"
    )
    require(
        "hreflang-not-reciprocal" in codes(audit(broken_hreflang)),
        "broken hreflang reciprocity was not detected",
    )

    conflicting_canonical = deepcopy(site)
    conflicting_canonical["pages"][3]["canonical"] = (
        "https://example.test/old/guide/"
    )
    require(
        "canonical-redirect-conflict" in codes(audit(conflicting_canonical)),
        "canonical/redirect conflict was not detected",
    )

    multi_hop = deepcopy(site)
    multi_hop["redirects"]["https://example.test/old/guide/"] = (
        "https://example.test/new/guide/"
    )
    multi_hop["redirects"]["https://example.test/new/guide/"] = (
        "https://example.test/ar/guide/"
    )
    require(
        "redirect-multiple-hops" in codes(audit(multi_hop)),
        "multi-hop redirect was not detected",
    )

    missing_title = deepcopy(site)
    missing_title["pages"][0]["title"] = ""
    require(
        "missing-content-title" in codes(audit(missing_title)),
        "missing content title was not detected",
    )

    blocked_by_robots = deepcopy(site)
    blocked_by_robots["robots"]["disallow"] = ["/ar/"]
    require(
        "robots-blocked" in codes(audit(blocked_by_robots)),
        "robots block was not detected",
    )

    print(
        "PASS: 5 URLs AR/EN; baseline=orphan-page(1); "
        "negative controls=hreflang-not-reciprocal, canonical-redirect-conflict, "
        "redirect-multiple-hops, missing-content-title, robots-blocked"
    )


if __name__ == "__main__":
    main()
