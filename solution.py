"""
XML Sitemap Parser and URL Structure Analyzer

Generates a sample XML sitemap structure with 3 child sitemaps containing 380+ URLs,
analyzes URL patterns, freshness, and structure, and exports results to CSV files.
"""

import random
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Dict, Any, DefaultDict, Tuple
from urllib.parse import urlparse, parse_qs
from collections import defaultdict

import pandas as pd


class SitemapParser:
    """Parse XML sitemaps and analyze URL structures."""
    
    def parse_index(self, xml_string: str) -> List[str]:
        """Parse sitemap index and return child sitemap URLs."""
        try:
            root = ET.fromstring(xml_string)
            namespaces = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            sitemap_els = root.findall('ns:sitemap', namespaces)
            return [el.find('ns:loc', namespaces).text for el in sitemap_els]
        except (ET.ParseError, AttributeError) as e:
            print(f"XML parsing error: {e}")
            return []

    def parse_sitemap(self, xml_string: str) -> List[Dict[str, str]]:
        """Parse child sitemap and return URL metadata."""
        try:
            root = ET.fromstring(xml_string)
            namespaces = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            urls = []
            for url_el in root.findall('ns:url', namespaces):
                loc_el = url_el.find('ns:loc', namespaces)
                lastmod_el = url_el.find('ns:lastmod', namespaces)
                changefreq_el = url_el.find('ns:changefreq', namespaces)
                priority_el = url_el.find('ns:priority', namespaces)
                
                urls.append({
                    'url': loc_el.text if loc_el is not None else None,
                    'lastmod': lastmod_el.text if lastmod_el is not None else None,
                    'changefreq': changefreq_el.text if changefreq_el is not None else None,
                    'priority': priority_el.text if priority_el is not None else None
                })
            return urls
        except (ET.ParseError, AttributeError) as e:
            print(f"XML parsing error: {e}")
            return []

    def parse_url_structure(self, url: str) -> Dict[str, Any]:
        """Parse URL into structural components."""
        parsed = urlparse(url)
        path_parts = [p for p in parsed.path.strip('/').split('/') if p]
        return {
            'scheme': parsed.scheme,
            'domain': parsed.netloc,
            'path': parsed.path,
            'path_depth': len(path_parts),
            'path_parts': path_parts,
            'slug': path_parts[-1] if path_parts else '',
            'params': parse_qs(parsed.query)
        }

    def detect_url_pattern(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Detect URL patterns from a list of URLs."""
        patterns = []
        groups = defaultdict(list)
        
        # Group by domain and path depth
        for url in urls:
            structure = self.parse_url_structure(url)
            key = (structure['domain'], structure['path_depth'])
            groups[key].append(structure['path_parts'])
        
        # Generate patterns for each group
        for (domain, depth), parts_list in groups.items():
            common = []
            for i in range(min(len(p) for p in parts_list)):
                if all(p[i] == parts_list[0][i] for p in parts_list):
                    common.append(parts_list[0][i])
                else:
                    break
            
            # Build regex pattern
            regex_parts = []
            for i, part in enumerate(parts_list[0]):
                if i < len(common):
                    regex_parts.append(re.escape(common[i]))
                else:
                    is_numeric = all(p[i].isdigit() for p in parts_list)
                    regex_parts.append(r'\d+' if is_numeric else r'[^/]+')
            
            regex = fr'^/{"|".join(common) if common else ""}/{"|".join(regex_parts[len(common):])}$'
            regex = re.sub(r'\|', '/', regex)  # Fix path separators
            
            patterns.append({
                'domain': domain,
                'path_depth': depth,
                'common_prefix': '/'.join(common) if common else None,
                'regex_pattern': regex,
                'url_count': len(parts_list)
            })
        
        return sorted(patterns, key=lambda x: (-x['url_count'], x['domain']))

def generate_sitemap_index(child_sitemaps: List[str]) -> str:
    """Generate XML sitemap index."""
    xml = '''<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'''
    for url in child_sitemaps:
        xml += f'  <sitemap><loc>{url}</loc></sitemap>\n'
    return xml + '</sitemapindex>'

def generate_sitemap(urls: List[Dict[str, Any]]) -> str:
    """Generate XML sitemap from URL data."""
    xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'''
    for data in urls:
        xml += '  <url>\n'
        xml += f'    <loc>{data["url"]}</loc>\n'
        if data.get('lastmod'):
            xml += f'    <lastmod>{data["lastmod"]}</lastmod>\n'
        if data.get('changefreq'):
            xml += f'    <changefreq>{data["changefreq"]}</changefreq>\n'
        if data.get('priority') is not None:
            xml += f'    <priority>{data["priority"]}</priority>\n'
        xml += '  </url>\n'
    return xml + '</urlset>'

def generate_blog_posts(base_url: str, count: int) -> List[Dict[str, Any]]:
    """Generate blog post URLs with metadata."""
    urls = []
    start = datetime(2020, 1, 1)
    end = datetime(2023, 12, 31)
    delta = (end - start).days
    freqs = ['daily', 'weekly', 'monthly']
    
    for i in range(count):
        date = start + timedelta(days=random.randint(0, delta))
        slug = f"post-{i+1}-{random.choice(['seo', 'tech', 'marketing', 'design'])}"
        urls.append({
            'url': f"{base_url}/blog/{date.strftime('%Y/%m/%d')}/{slug}",
            'lastmod': date.strftime('%Y-%m-%d'),
            'changefreq': random.choice(freqs),
            'priority': round(random.uniform(0.5, 0.8), 2)
        })
    return urls

def generate_products(base_url: str, count: int) -> List[Dict[str, Any]]:
    """Generate product URLs with metadata."""
    categories = ['electronics', 'books', 'clothing', 'home', 'sports']
    subcats = {
        'electronics': ['phones', 'laptops', 'tablets'],
        'books': ['fiction', 'non-fiction', 'ebooks'],
        'clothing': ['men', 'women', 'kids'],
        'home': ['furniture', 'decor'],
        'sports': ['outdoor', 'fitness']
    }
    freqs = ['weekly', 'monthly']
    
    urls = []
    for i in range(count):
        cat = random.choice(categories)
        subcat = random.choice(subcats[cat])
        urls.append({
            'url': f"{base_url}/products/{cat}/{subcat}/item-{i+1}",
            'lastmod': None,
            'changefreq': random.choice(freqs),
            'priority': 0.7
        })
    return urls

def generate_static_pages(base_url: str, count: int) -> List[Dict[str, Any]]:
    """Generate static page URLs with metadata."""
    paths = ['/about', '/contact', '/services', '/privacy-policy', '/terms']
    urls = []
    for i in range(count):
        path = paths[i] if i < len(paths) else f'/page/{i+1}'
        urls.append({
            'url': f"{base_url}{path}",
            'lastmod': None,
            'changefreq': 'monthly',
            'priority': 0.6
        })
    return urls

def analyze_freshness(urls_with_dates: List[Dict[str, str]]) -> Dict[str, Any]:
    """Analyze URL freshness based on lastmod dates."""
    now = datetime.now()
    ages, freq_counts = [], defaultdict(int)
    
    for url in urls_with_dates:
        if not url['lastmod']:
            continue
        try:
            lastmod = datetime.strptime(url['lastmod'], '%Y-%m-%d')
            age = (now - lastmod).days
            ages.append(age)
            freq_counts[url['changefreq']] += 1
        except ValueError:
            continue
    
    return {
        'distribution': dict(freq_counts),
        'avg_age': sum(ages)/len(ages) if ages else 0,
        'total': len(ages)
    }

def analyze_url_structure(url_structures: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze URL path structure patterns."""
    depth_counts = defaultdict(int)
    prefix_counts = defaultdict(int)
    
    for structure in url_structures:
        depth_counts[structure['path_depth']] += 1
        for i in range(1, structure['path_depth'] + 1):
            prefix = '/'.join(structure['path_parts'][:i])
            prefix_counts[prefix] += 1
    
    return {
        'depth_distribution': dict(depth_counts),
        'prefix_counts': dict(sorted(prefix_counts.items(), key=lambda x: x[1], reverse=True))
    }

def find_orphan_patterns(urls: List[str], patterns: List[Dict[str, str]]) -> List[str]:
    """Find URLs that don't match any pattern."""
    return [url for url in urls if not any(
        re.match(p['regex_pattern'], urlparse(url).path) for p in patterns
    )]

def main():
    """Main execution flow."""
    print("── XML SITEMAP GENERATION ──")
    base_url = 'http://example.com'
    child_sitemaps = [
        f'{base_url}/sitemap_posts.xml',
        f'{base_url}/sitemap_products.xml',
        f'{base_url}/sitemap_pages.xml'
    ]
    
    # Generate sitemap XML content
    blog_urls = generate_blog_posts(base_url, 150)
    product_urls = generate_products(base_url, 200)
    page_urls = generate_static_pages(base_url, 30)
    
    sitemap_index = generate_sitemap_index(child_sitemaps)
    posts_xml = generate_sitemap(blog_urls)
    products_xml = generate_sitemap(product_urls)
    pages_xml = generate_sitemap(page_urls)
    
    print("Generated sitemaps with:")
    print(f"  Posts: {len(blog_urls)} URLs")
    print(f"  Products: {len(product_urls)} URLs")
    print(f"  Pages: {len(page_urls)} URLs")

    print("\n── PARSING SITEMAPS ──")
    parser = SitemapParser()
    
    # Parse index
    parsed_sitemaps = parser.parse_index(sitemap_index)
    print(f"Parsed {len(parsed_sitemaps)} child sitemaps")
    
    # Parse all URLs
    all_urls = []
    for sitemap_url in parsed_sitemaps:
        xml = posts_xml if 'posts' in sitemap_url else products_xml if 'products' in sitemap_url else pages_xml
        all_urls.extend(parser.parse_sitemap(xml))
    
    print(f"Parsed total URLs: {len(all_urls)}")

    print("\n── URL STRUCTURE ANALYSIS ──")
    # Parse URL structures
    url_structures = [parser.parse_url_structure(url['url']) for url in all_urls]
    
    # Detect patterns
    patterns = parser.detect_url_pattern([url['url'] for url in all_urls])
    print(f"Detected {len(patterns)} URL patterns")
    
    # Analyze freshness
    urls_with_dates = [u for u in all_urls if u['lastmod']]
    freshness = analyze_freshness(urls_with_dates)
    print(f"Freshness analysis: {freshness['total']} URLs analyzed, avg age {freshness['avg_age']:.1f} days")

    print("\n── SAVING RESULTS ──")
    # Save all URLs
    all_urls_df = pd.DataFrame([{
        'url': u['url'],
        'lastmod': u['lastmod'],
        'changefreq': u['changefreq'],
        'priority': float(u['priority']) if u['priority'] else None,
        'scheme': s['scheme'],
        'domain': s['domain'],
        'path': s['path'],
        'path_depth': s['path_depth'],
        'slug': s['slug'],
        'params': str(s['params'])
    } for u, s in zip(all_urls, url_structures)])
    all_urls_df.to_csv('all_urls.csv', index=False)
    print("Saved: all_urls.csv")

    # Save patterns
    patterns_df = pd.DataFrame(patterns)
    patterns_df.to_csv('url_patterns.csv', index=False)
    print("Saved: url_patterns.csv")

    # Save analysis
    analysis_data = []
    # Freshness
    analysis_data.append(['FRESHNESS ANALYSIS', '', '', ''])
    analysis_data.append(['Total Analyzed URLs', freshness['total'], '', ''])
    for freq, count in freshness['distribution'].items():
        analysis_data.append(['Changefreq Distribution', freq, count, f"{count/len(all_urls)*100:.1f}%"])
    analysis_data.append(['Average Age (days)', f"{freshness['avg_age']:.1f}", '', ''])
    
    # Structure
    structure = analyze_url_structure(url_structures)
    analysis_data.append(['', 'STRUCTURE ANALYSIS', '', ''])
    analysis_data.append(['Path Depth Distribution', '', '', ''])
    for depth, count in structure['depth_distribution'].items():
        analysis_data.append(['Path Depth', depth, count, f"{count/len(all_urls)*100:.1f}%"])
    
    analysis_df = pd.DataFrame(analysis_data, columns=['Category', 'Detail', 'Value', 'Percentage'])
    analysis_df.to_csv('url_analysis.csv', index=False)
    print("Saved: url_analysis.csv")

    print("\n── SUMMARY ──")
    print(f"Total URLs: {len(all_urls)}")
    print(f"Breakdown: Posts={len(blog_urls)}, Products={len(product_urls)}, Pages={len(page_urls)}")
    priorities = [float(u['priority']) for u in all_urls if u['priority'] is not None]
    avg_prio = sum(priorities)/len(priorities) if priorities else 0.0
    print(f"Average Priority: {avg_prio:.2f}")
    print("Freshness Distribution:")
    for freq, count in freshness['distribution'].items():
        print(f"  {freq}: {count} URLs ({count/len(all_urls)*100:.1f}%)")

if __name__ == '__main__':
    main()