import os
import requests
from typing import Dict, Any, List
from bs4 import BeautifulSoup
from config import Config

class InputHandler:
    def __init__(self):
        self.max_file_size = Config.MAX_FILE_SIZE
        self.supported_extensions = Config.SUPPORTED_EXTENSIONS
    
    def process_input(self, input_type: str, input_source: str) -> Dict[str, Any]:
        """Process URL input only"""
        try:
            if input_type == "url":
                return self._process_url(input_source)
            else:
                raise ValueError(f"Only URL input is supported. Got input_type: {input_type}")
        except Exception as e:
            raise Exception(f"Failed to process {input_type} input: {str(e)}")
    
    def _process_url(self, url: str) -> Dict[str, Any]:
        """Process URL input and extract content from all pages of the site"""
        try:
            # Validate URL
            if not self._is_valid_url(url):
                raise ValueError(f"Invalid URL: {url}")
            
            print(f"🔍 Starting comprehensive site analysis for: {url}")
            
            # Crawl all pages of the site
            crawled_pages = self._crawl_site_pages(url)
            
            if not crawled_pages:
                raise Exception(f"No pages found for URL: {url}")
            
            print(f"📄 Found {len(crawled_pages)} pages to analyze")
            
            # Process each crawled page
            pages_data = []
            total_issues = []
            
            for i, page in enumerate(crawled_pages, 1):
                print(f"🔍 Analyzing page {i}/{len(crawled_pages)}: {page['url']}")
                
                soup = page["soup"]
                page_result = {
                    "url": page["url"],
                    "title": page["title"],
                    "status_code": page["status_code"],
                    "content": page["content"],
                    "content_length": len(page["content"]),
                    "meta_description": self._extract_meta_description(soup),
                    "meta_keywords": self._extract_meta_keywords(soup),
                    "headers": self._extract_headers(soup),
                    "links": self._extract_links(soup),
                    "images": self._extract_images(soup),
                    "text_content": self._extract_text_content(soup),
                    "word_count": self._count_words(soup),
                    "language": self._detect_language(soup),
                    "canonical_url": self._extract_canonical_url(soup),
                    "robots_meta": self._extract_robots_meta(soup),
                    "viewport": self._extract_viewport(soup),
                    "missing_alt_tags": [img["src"] for img in self._extract_images(soup) if not img["has_alt"]],
                    "header_issues": self._analyze_header_issues(soup),
                    "title_issues": self._analyze_title_issues(soup),
                    "meta_description_issues": self._analyze_meta_description_issues(soup)
                }
                
                # Collect issues for summary
                page_issues = []
                if not page_result["meta_description"]:
                    page_issues.append("Missing meta description")
                if not page_result["viewport"]:
                    page_issues.append("Missing viewport meta tag")
                if page_result["missing_alt_tags"]:
                    page_issues.append(f"{len(page_result['missing_alt_tags'])} images missing alt tags")
                if page_result["header_issues"]:
                    page_issues.extend(page_result["header_issues"])
                if page_result["title_issues"]:
                    page_issues.extend(page_result["title_issues"])
                if page_result["meta_description_issues"]:
                    page_issues.extend(page_result["meta_description_issues"])
                
                if page_issues:
                    total_issues.extend([f"{page['url']}: {issue}" for issue in page_issues])
                
                pages_data.append(page_result)
            
            # Calculate site-wide statistics
            total_words = sum(page["word_count"] for page in pages_data)
            avg_content_length = sum(page["content_length"] for page in pages_data) / len(pages_data)
            pages_with_meta_desc = len([p for p in pages_data if p["meta_description"]])
            pages_with_viewport = len([p for p in pages_data if p["viewport"]])
            total_missing_alt_tags = sum(len(p["missing_alt_tags"]) for p in pages_data)
            
            result = {
                "input_type": "url",
                "source": url,
                "site_analysis": True,
                "total_pages": len(crawled_pages),
                "pages": pages_data,
                "site_summary": {
                    "total_pages_analyzed": len(pages_data),
                    "total_words": total_words,
                    "average_content_length": avg_content_length,
                    "pages_with_meta_description": pages_with_meta_desc,
                    "pages_with_viewport": pages_with_viewport,
                    "meta_description_coverage": (pages_with_meta_desc / len(pages_data)) * 100,
                    "viewport_coverage": (pages_with_viewport / len(pages_data)) * 100,
                    "total_missing_alt_tags": total_missing_alt_tags,
                    "total_issues_found": len(total_issues),
                    "critical_issues": total_issues[:10]  # Show top 10 issues
                },
                "all_issues": total_issues
            }
            
            print(f"✅ Site analysis completed: {len(pages_data)} pages analyzed, {len(total_issues)} issues found")
            
            return result
            
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch URL {url}: {str(e)}")
        except Exception as e:
            raise Exception(f"Error processing URL {url}: {str(e)}")
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        import re
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return url_pattern.match(url) is not None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else ""
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc:
            meta_desc = soup.find('meta', attrs={'property': 'og:description'})
        return meta_desc.get('content', '').strip() if meta_desc else ""
    
    def _extract_meta_keywords(self, soup: BeautifulSoup) -> str:
        """Extract meta keywords"""
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        return meta_keywords.get('content', '').strip() if meta_keywords else ""
    
    def _extract_headers(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all header tags"""
        headers = {"h1": [], "h2": [], "h3": [], "h4": [], "h5": [], "h6": []}
        for level in headers.keys():
            for header in soup.find_all(level):
                text = header.get_text().strip()
                if text:
                    headers[level].append(text)
        return headers
    
    def _get_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract all links from the page"""
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text('').strip()
            
            if href and text:
                links.append({
                    "url": href,
                    "text": text,
                    "is_internal": self._is_internal_link(href, soup)
                })
        
        return links
    
    def _extract_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract all links from the page"""
        return self._get_links(soup)
    
    def _crawl_site_pages(self, base_url: str) -> List[Dict[str, Any]]:
        """Crawl all pages of the website to find all HTML pages"""
        import requests
        from bs4 import BeautifulSoup
        from urllib.parse import urljoin, urlparse
        import time
        
        try:
            # Use same headers as main request for consistency
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0'
            }
            
            # Use session for better handling
            session = requests.Session()
            session.headers.update(headers)
            
            # Get the homepage first
            response = session.get(base_url, timeout=Config.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all internal links with better filtering
            internal_links = []
            for link in soup.find_all('a', href=True):
                href = link.get('href', '').strip()
                if not href:
                    continue
                
                # Skip invalid links
                if (href.startswith('#') or 
                    href.startswith('javascript:') or 
                    href.startswith('mailto:') or 
                    href.startswith('tel:') or
                    href.startswith('ftp:') or
                    href.endswith('.pdf') or
                    href.endswith('.doc') or
                    href.endswith('.zip')):
                    continue
                
                # Check if internal link
                if self._is_internal_link(href, base_url):
                    internal_links.append(href)
            
            # Get unique internal links and normalize them
            unique_links = []
            seen_urls = set()
            for link in internal_links:
                # Convert relative to absolute URL
                if link.startswith('/'):
                    full_url = urljoin(base_url, link)
                elif not link.startswith('http'):
                    full_url = urljoin(base_url, link)
                else:
                    full_url = link
                
                # Remove fragments and query strings for uniqueness
                from urllib.parse import urlparse, urlunparse
                parsed = urlparse(full_url)
                clean_url = urlunparse((
                    parsed.scheme,
                    parsed.netloc,
                    parsed.path,
                    '',  # Remove params
                    '',  # Remove query
                    ''   # Remove fragment
                ))
                
                if clean_url not in seen_urls and clean_url != base_url:
                    seen_urls.add(clean_url)
                    unique_links.append(full_url)
            
            crawled_pages = []
            
            # Start with the homepage
            crawled_pages.append({
                "url": base_url,
                "content": response.text,
                "soup": soup,
                "title": soup.title.string if soup.title else "",
                "status_code": response.status_code
            })
            
            # Crawl other internal pages (increased limit for larger sites)
            crawl_limit = min(20, len(unique_links))  # Increased from 10 to 20
            for link_url in unique_links[:crawl_limit]:
                if link_url == base_url:
                    continue  # Skip homepage, already have it
                
                try:
                    # Convert relative URL to absolute
                    if link_url.startswith('/'):
                        full_url = urljoin(base_url, link_url)
                    else:
                        full_url = link_url
                    
                    print(f"Crawling page: {full_url}")
                    
                    page_response = session.get(full_url, timeout=Config.REQUEST_TIMEOUT)
                    page_response.raise_for_status()
                    
                    page_soup = BeautifulSoup(page_response.content, 'html.parser')
                    
                    crawled_pages.append({
                        "url": full_url,
                        "content": page_response.text,
                        "soup": page_soup,
                        "title": page_soup.title.string if page_soup.title else "",
                        "status_code": page_response.status_code
                    })
                    
                    # Small delay to avoid overwhelming the server
                    time.sleep(1)
                    
                except Exception as e:
                    print(f"Failed to crawl {full_url}: {str(e)}")
                    continue
            
            return crawled_pages
            
        except Exception as e:
            raise Exception(f"Failed to crawl site pages: {str(e)}")
    
    def _extract_images(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract all images"""
        images = []
        for img in soup.find_all('img'):
            images.append({
                "src": img.get('src', '').strip(),
                "alt": img.get('alt', '').strip(),
                "title": img.get('title', '').strip(),
                "width": img.get('width', '').strip(),
                "height": img.get('height', '').strip(),
                "has_alt": bool(img.get('alt', '').strip())
            })
        return images
    
    def _extract_text_content(self, soup: BeautifulSoup) -> str:
        """Extract clean text content"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        return soup.get_text(separator=' ', strip=True)
    
    def _count_words(self, soup: BeautifulSoup) -> int:
        """Count words in text content"""
        text = self._extract_text_content(soup)
        words = text.split()
        return len(words)
    
    def _detect_language(self, soup: BeautifulSoup) -> str:
        """Detect page language"""
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            return html_tag.get('lang')
        
        # Try to detect from meta tags
        meta_lang = soup.find('meta', attrs={'http-equiv': 'content-language'})
        if meta_lang:
            return meta_lang.get('content', '').strip()
        
        return "unknown"
    
    def _extract_canonical_url(self, soup: BeautifulSoup) -> str:
        """Extract canonical URL"""
        canonical = soup.find('link', attrs={'rel': 'canonical'})
        return canonical.get('href', '').strip() if canonical else ""
    
    def _extract_robots_meta(self, soup: BeautifulSoup) -> str:
        """Extract robots meta tag"""
        robots = soup.find('meta', attrs={'name': 'robots'})
        return robots.get('content', '').strip() if robots else ""
    
    def _extract_viewport(self, soup: BeautifulSoup) -> str:
        """Extract viewport meta tag"""
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        return viewport.get('content', '').strip() if viewport else ""
    
    def _extract_charset(self, response, soup: BeautifulSoup) -> str:
        """Extract character encoding"""
        # Try from HTTP headers
        if response and 'content-type' in response.headers:
            content_type = response.headers['content-type']
            if 'charset=' in content_type:
                return content_type.split('charset=')[1].strip()
        
        # Try from meta tag
        meta_charset = soup.find('meta', attrs={'charset': True})
        if meta_charset:
            return meta_charset.get('charset', '').strip()
        
        return "UTF-8"
    
    def _extract_technical_seo_info(self, response, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract technical SEO information"""
        info = {}
        
        if response:
            # HTTP headers
            info["response_headers"] = dict(response.headers)
            info["server"] = response.headers.get('Server', '')
            info["content_type"] = response.headers.get('Content-Type', '')
            info["cache_control"] = response.headers.get('Cache-Control', '')
            info["last_modified"] = response.headers.get('Last-Modified', '')
            info["etag"] = response.headers.get('ETag', '')
            
            # Security headers
            info["x_frame_options"] = response.headers.get('X-Frame-Options', '')
            info["x_content_type_options"] = response.headers.get('X-Content-Type-Options', '')
            info["x_xss_protection"] = response.headers.get('X-XSS-Protection', '')
            info["strict_transport_security"] = response.headers.get('Strict-Transport-Security', '')
            info["content_security_policy"] = response.headers.get('Content-Security-Policy', '')
        
        return info
    
    def _is_internal_link(self, url: str, base_url: str = None) -> bool:
        """Check if link is internal"""
        if not base_url:
            return not (url.startswith('http') or url.startswith('//'))
        
        from urllib.parse import urlparse
        try:
            # Parse both URLs
            parsed_url = urlparse(url)
            parsed_base = urlparse(base_url)
            
            # If URL is absolute, check if same domain
            if url.startswith('http'):
                return parsed_url.netloc == parsed_base.netloc
            # If URL starts with //, it's protocol-relative
            elif url.startswith('//'):
                return parsed_url.netloc == parsed_base.netloc
            # Otherwise, it's relative and thus internal
            else:
                return True
        except:
            return not (url.startswith('http') or url.startswith('//'))
    
    def _is_external_link(self, url: str) -> bool:
        """Check if link is external"""
        return url.startswith('http') or url.startswith('//')
    
    def _analyze_header_issues(self, soup: BeautifulSoup) -> List[str]:
        """Analyze header tag issues"""
        issues = []
        headers = self._extract_headers(soup)
        
        # Check for missing H1
        if not headers.get("h1"):
            issues.append("Missing H1 tag")
        elif len(headers["h1"]) > 1:
            issues.append(f"Multiple H1 tags found ({len(headers['h1'])})")
        
        # Check for missing H2 tags
        if not headers.get("h2"):
            issues.append("Missing H2 tags for content structure")
        
        return issues
    
    def _analyze_title_issues(self, soup: BeautifulSoup) -> List[str]:
        """Analyze title tag issues"""
        issues = []
        title = self._extract_title(soup)
        
        if not title:
            issues.append("Missing title tag")
        else:
            if len(title) < 30:
                issues.append("Title too short (< 30 characters)")
            elif len(title) > 60:
                issues.append("Title too long (> 60 characters)")
        
        return issues
    
    def _analyze_meta_description_issues(self, soup: BeautifulSoup) -> List[str]:
        """Analyze meta description issues"""
        issues = []
        meta_desc = self._extract_meta_description(soup)
        
        if not meta_desc:
            issues.append("Missing meta description")
        else:
            if len(meta_desc) < 120:
                issues.append("Meta description too short (< 120 characters)")
            elif len(meta_desc) > 160:
                issues.append("Meta description too long (> 160 characters)")
        
        return issues
    
