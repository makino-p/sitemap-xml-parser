# sitemap-xml-parser

> Data Extraction — XML Sitemap Parser & URL Analyzer

`Data Extraction` `XML Parsing` `Automation` `CSV`

---

## Overview

Create a professional XML sitemap parser and URL structure analyzer.

Requirements:
- Generate a realistic XML sitemap programmatically (since we can't fetch a real one):
  Create sitemap_index.xml pointing to 3 child sitemaps:
  * sitemap_posts.xml — 150 blog post URLs with lastmod, changefreq, priority
  * sitemap_products.xml — 200 product URLs
  * sitemap_pages.xml — 30 static page URLs

- SitemapParser class:
  * parse_index(xml_string) → list of child sitemap URLs
  * parse_sitemap(xml_string) → list of {url, lastmod, changefreq, priority}
  * parse_url_structure(url) → {scheme, domain,

## Features

- Generate a realistic XML sitemap programmatically (since we can't fetch a real one):
- sitemap_posts.xml — 150 blog post URLs with lastmod, changefreq, priority
- sitemap_products.xml — 200 product URLs
- sitemap_pages.xml — 30 static page URLs
- SitemapParser class:
- parse_index(xml_string) → list of child sitemap URLs
- parse_sitemap(xml_string) → list of {url, lastmod, changefreq, priority}
- parse_url_structure(url) → {scheme, domain, path_depth, path_parts, slug, params}
- detect_url_pattern(urls) → regex patterns for URL types
- Analysis functions:
- analyze_freshness(urls_with_dates) → by changefreq distribution, age in days
- analyze_url_structure(urls) → depth distribution, common path prefixes
- find_orphan_patterns(urls) → URLs that don't match any detected pattern
- Save: all_urls.csv, url_analysis.csv, url_patterns.csv
- Print: total URLs, breakdown by sitemap, avg priority, freshness distribution

---

## Tech Stack

| Library | Purpose |
|---|---|
| `pandas` | Data processing |

---

## Quick Start

```bash
git clone https://github.com/makino-p/sitemap-xml-parser.git
cd sitemap-xml-parser
pip install pandas
python solution.py
```

## Dependencies

```bash
pip install pandas
```

## Key Functions

- `generate_sitemap_index()`
- `generate_sitemap()`
- `generate_blog_posts()`
- `generate_products()`
- `generate_static_pages()`
- `analyze_freshness()`
- `analyze_url_structure()`
- `find_orphan_patterns()`
- `main()`
- `parse_index()`
- `parse_sitemap()`
- `parse_url_structure()`
- `detect_url_pattern()`

## Output Files

| File | Description |
|---|---|
| `.git` | Generated output |
| `all_urls.csv` | Generated output |
| `url_analysis.csv` | Generated output |
| `url_patterns.csv` | Generated output |

---

## Project Stats

- **Lines of code**: 343
- **Functions**: 13
- **Output files**: 4

---

## Skills Demonstrated

`Data Extraction` `XML Parsing` `Automation` `CSV`

---

## License

MIT
