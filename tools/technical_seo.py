from typing import Dict, Any, List
import requests
from urllib.parse import urljoin, urlparse
from utils.ai_studio_client import AIStudioClient

class TechnicalSEOTools:
    def __init__(self):
        self.ai_client = AIStudioClient()
    
    def analyze_page_speed(self, url: str, content: str) -> Dict[str, Any]:
        """Analyze page speed and performance"""
        try:
            # Get page load time
            load_time = self._measure_load_time(url)
            
            # Create prompt for AI Studio analysis
            # Extract specific technical issues first
            soup = BeautifulSoup(content, 'html.parser')
            specific_issues = []
            
            # Check for missing alt tags
            images_without_alt = []
            for img in soup.find_all('img'):
                if not img.get('alt') or img.get('alt', '').strip() == '':
                    src = img.get('src', 'unknown')
                    images_without_alt.append(f"Image '{src}' missing alt tag")
            
            # Check for render-blocking resources
            render_blocking_css = []
            css_links = soup.find_all('link', rel='stylesheet')
            for css in css_links:
                href = css.get('href', 'unknown')
                if 'async' not in str(css) and 'defer' not in str(css):
                    render_blocking_css.append(f"CSS file '{href}' is render-blocking")
            
            # Check for large images
            large_images = []
            for img in soup.find_all('img'):
                src = img.get('src', '')
                if 'large' in src.lower() or 'big' in src.lower() or len(str(img.get('width', ''))) > '1000':
                    large_images.append(f"Image '{src}' may be too large for web")
            
            specific_issues.extend(images_without_alt + render_blocking_css + large_images)
            
            prompt = f"""
            Analyze the page speed and performance aspects of this webpage from {url}.
            
            Page load time measured: {load_time:.2f} seconds
            
            SPECIFIC ISSUES ALREADY IDENTIFIED:
            {chr(10).join(specific_issues[:10]) if specific_issues else "No specific issues identified"}
            
            Content to analyze:
            {content[:5000]}
            
            Please provide SPECIFIC findings in your response:
            1. Page speed score (0-100)
            2. List specific issues with exact element names and URLs
            3. For each issue, provide the exact HTML element or file name
            4. Include missing alt tags with specific image src values
            5. Include render-blocking CSS/JS with exact file names
            6. Include broken links with exact URLs
            
            Focus on SPECIFIC, actionable issues like:
            - "Image 'logo.png' missing alt tag"
            - "CSS file 'styles.css' is render-blocking"
            - "Link '/about-us' returns 404 error"
            """
            
            analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            return {
                "load_time": load_time,
                "ai_analysis": analysis,
                "score": analysis.get("overall_score", 0),
                "issues": analysis.get("priority_issues", []),
                "recommendations": analysis.get("recommendations", [])
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "load_time": 0,
                "score": 0,
                "issues": [f"Page speed analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_mobile_responsiveness(self, url: str, content: str) -> Dict[str, Any]:
        """Analyze mobile responsiveness"""
        try:
            # Extract mobile-related information
            mobile_info = self._extract_mobile_info(content)
            
            prompt = f"""
            Analyze the mobile responsiveness of this webpage from {url}.
            
            Mobile viewport found: {mobile_info.get('viewport', 'Not found')}
            Touch icons found: {len(mobile_info.get('touch_icons', []))}
            Mobile-specific CSS detected: {mobile_info.get('mobile_css', False)}
            
            Content to analyze:
            {content[:5000]}
            
            Please provide:
            1. Mobile responsiveness score (0-100)
            2. Mobile usability issues
            3. Recommendations for mobile optimization
            4. Touch-friendliness assessment
            
            Focus on:
            - Viewport configuration
            - Touch target sizes
            - Readability on mobile
            - Horizontal scrolling issues
            - Mobile navigation
            - Image optimization for mobile
            """
            
            analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            return {
                "mobile_info": mobile_info,
                "ai_analysis": analysis,
                "score": analysis.get("overall_score", 0),
                "issues": analysis.get("priority_issues", []),
                "recommendations": analysis.get("recommendations", [])
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Mobile responsiveness analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_ssl_security(self, url: str) -> Dict[str, Any]:
        """Analyze SSL certificate and security"""
        try:
            parsed_url = urlparse(url)
            is_https = parsed_url.scheme == 'https'
            
            if not is_https:
                return {
                    "secure": False,
                    "score": 0,
                    "issues": ["Website does not use HTTPS"],
                    "recommendations": ["Implement SSL certificate to enable HTTPS"],
                    "certificate_info": None
                }
            
            # Get SSL certificate information
            cert_info = self._get_ssl_certificate_info(parsed_url.netloc)
            
            prompt = f"""
            Analyze the security implementation of this website: {url}
            
            SSL Certificate Information:
            {cert_info}
            
            Please provide:
            1. Security score (0-100)
            2. Security issues found
            3. Recommendations for security improvement
            
            Focus on:
            - SSL certificate validity and configuration
            - Security headers implementation
            - HTTPS enforcement
            - Mixed content issues
            - Certificate chain validity
            """
            
            analysis = self.ai_client.generate_seo_analysis(prompt, "")
            
            return {
                "secure": True,
                "certificate_info": cert_info,
                "ai_analysis": analysis,
                "score": analysis.get("overall_score", 0),
                "issues": analysis.get("priority_issues", []),
                "recommendations": analysis.get("recommendations", [])
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "secure": False,
                "score": 0,
                "issues": [f"SSL security analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_sitemap(self, base_url: str) -> Dict[str, Any]:
        """Analyze sitemap availability and structure"""
        try:
            sitemap_urls = [
                urljoin(base_url, '/sitemap.xml'),
                urljoin(base_url, '/sitemap_index.xml'),
                urljoin(base_url, '/sitemap.xml.gz')
            ]
            
            found_sitemaps = []
            sitemap_analysis = {}
            specific_issues = []
            
            for sitemap_url in sitemap_urls:
                try:
                    response = requests.get(sitemap_url, timeout=10)
                    if response.status_code == 200:
                        found_sitemaps.append(sitemap_url)
                        sitemap_analysis[sitemap_url] = self._analyze_sitemap_content(response.text, sitemap_url)
                        specific_issues.append(f"sitemap.xml found at {sitemap_url}")
                    else:
                        specific_issues.append(f"sitemap.xml not found at {sitemap_url} (HTTP {response.status_code})")
                except Exception as e:
                    specific_issues.append(f"sitemap.xml not found at {sitemap_url} ({str(e)})")
            
            if not found_sitemaps:
                return {
                    "found": False,
                    "score": 0,
                    "specific_issues": specific_issues,
                    "recommendations": ["Create XML sitemap at /sitemap.xml"],
                    "sitemaps": {}
                }
            
            # Create specific findings for found sitemaps
            for sitemap_url, analysis in sitemap_analysis.items():
                if "error" in analysis:
                    specific_issues.append(f"sitemap.xml found at {sitemap_url} but has parsing errors")
                elif analysis.get("type") == "urlset":
                    url_count = analysis.get("count", 0)
                    specific_issues.append(f"sitemap.xml found at {sitemap_url} with {url_count} URLs")
                elif analysis.get("type") == "sitemapindex":
                    sitemap_count = analysis.get("count", 0)
                    specific_issues.append(f"sitemap index found at {sitemap_url} with {sitemap_count} sitemaps")
            
            # Use AI Studio to analyze sitemap structure
            prompt = f"""
            Analyze the sitemap structure for {base_url}
            
            Found sitemaps: {found_sitemaps}
            Sitemap analysis: {sitemap_analysis}
            
            SPECIFIC FINDINGS ALREADY IDENTIFIED:
            {chr(10).join(specific_issues)}
            
            Please provide SPECIFIC findings:
            1. Sitemap quality score (0-100)
            2. List exact sitemap issues
            3. For missing sitemaps, specify which URLs were checked
            4. Include URL count information
            5. Provide specific structure problems
            
            Focus on SPECIFIC findings like:
            - "sitemap.xml found at /sitemap.xml with 150 URLs"
            - "sitemap.xml not found at /sitemap.xml (HTTP 404)"
            - "sitemap.xml found but contains only 5 URLs (should have more)"
            """
            
            analysis = self.ai_client.generate_seo_analysis(prompt, str(sitemap_analysis))
            
            return {
                "found": True,
                "sitemaps": sitemap_analysis,
                "ai_analysis": analysis,
                "score": analysis.get("overall_score", 0),
                "specific_issues": specific_issues + analysis.get("priority_issues", []),
                "recommendations": analysis.get("recommendations", [])
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "found": False,
                "score": 0,
                "specific_issues": [f"Sitemap analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_robots_txt(self, base_url: str) -> Dict[str, Any]:
        """Analyze robots.txt file"""
        try:
            robots_url = urljoin(base_url, '/robots.txt')
            
            response = requests.get(robots_url, timeout=10)
            
            if response.status_code != 200:
                return {
                    "found": False,
                    "score": 0,
                    "specific_issues": [f"robots.txt not found at {robots_url} (HTTP {response.status_code})"],
                    "recommendations": ["Create robots.txt file at root of website"],
                    "content": "",
                    "directives": []
                }
            
            content = response.text
            directives = self._parse_robots_txt(content)
            
            # Create specific findings for robots.txt
            specific_issues = []
            if not directives:
                specific_issues.append("robots.txt found but contains no valid directives")
            else:
                specific_issues.append(f"robots.txt found with {len(directives)} directives")
                
                # Check for common issues
                user_agents = set()
                for directive in directives:
                    if directive.get("type") == "user-agent":
                        user_agents.add(directive.get("value", ""))
                
                if "*" not in user_agents:
                    specific_issues.append("robots.txt missing wildcard (*) user-agent directive")
                
                # Check for sitemap reference
                has_sitemap = any(directive.get("type") == "sitemap" for directive in directives)
                if not has_sitemap:
                    specific_issues.append("robots.txt missing sitemap reference")
            
            prompt = f"""
            Analyze the robots.txt file for {base_url}
            
            Content:
            {content}
            
            Parsed directives: {directives}
            
            SPECIFIC FINDINGS ALREADY IDENTIFIED:
            {chr(10).join(specific_issues)}
            
            Please provide SPECIFIC findings:
            1. robots.txt quality score (0-100)
            2. List exact directive issues
            3. For missing elements, specify what's missing
            4. Include exact user-agent issues
            5. Provide specific syntax problems
            
            Focus on SPECIFIC findings like:
            - "robots.txt found but missing sitemap reference"
            - "robots.txt found but no wildcard (*) user-agent"
            - "robots.txt not found at /robots.txt"
            """
            
            analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            return {
                "found": True,
                "content": content,
                "directives": directives,
                "ai_analysis": analysis,
                "score": analysis.get("overall_score", 0),
                "specific_issues": specific_issues + analysis.get("priority_issues", []),
                "recommendations": analysis.get("recommendations", [])
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "found": False,
                "score": 0,
                "specific_issues": [f"robots.txt analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def _measure_load_time(self, url: str) -> float:
        """Measure page load time"""
        try:
            start_time = requests.get(url, stream=True, timeout=30)
            if start_time.status_code == 200:
                return start_time.elapsed.total_seconds()
        except:
            pass
        return 0.0
    
    def _extract_mobile_info(self, content: str) -> Dict[str, Any]:
        """Extract mobile-related information from content"""
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup(content, 'html.parser')
        
        mobile_info = {
            "viewport": "",
            "touch_icons": [],
            "mobile_css": False,
            "responsive_images": False
        }
        
        # Check viewport meta tag
        viewport_meta = soup.find('meta', attrs={'name': 'viewport'})
        if viewport_meta:
            mobile_info["viewport"] = viewport_meta.get('content', '')
        
        # Check touch icons
        touch_icon_selectors = [
            'link[rel="apple-touch-icon"]',
            'link[rel="apple-touch-icon-precomposed"]',
            'link[rel="icon"][sizes*=""]'
        ]
        
        for selector in touch_icon_selectors:
            icons = soup.select(selector)
            for icon in icons:
                mobile_info["touch_icons"].append({
                    "rel": icon.get('rel', ''),
                    "sizes": icon.get('sizes', ''),
                    "href": icon.get('href', '')
                })
        
        # Check for mobile CSS
        mobile_indicators = [
            '@media',
            'viewport',
            'mobile',
            'responsive'
        ]
        
        for indicator in mobile_indicators:
            if indicator.lower() in content.lower():
                mobile_info["mobile_css"] = True
                break
        
        # Check for responsive images
        if 'srcset' in content or 'sizes' in content:
            mobile_info["responsive_images"] = True
        
        return mobile_info
    
    def _get_ssl_certificate_info(self, hostname: str) -> Dict[str, Any]:
        """Get SSL certificate information"""
        try:
            import ssl
            import socket
            from datetime import datetime
            
            context = ssl.create_default_context()
            
            with socket.create_connection((hostname, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    return {
                        "subject": dict(x[0] for x in cert.get("subject", [])),
                        "issuer": dict(x[0] for x in cert.get("issuer", [])),
                        "version": cert.get("version"),
                        "serial_number": cert.get("serialNumber"),
                        "not_before": cert.get("notBefore"),
                        "not_after": cert.get("notAfter"),
                        "subject_alt_name": cert.get("subjectAltName", []),
                        "valid_days": self._calculate_valid_days(cert.get("notAfter")),
                        "is_valid": self._is_certificate_valid(cert.get("notAfter"))
                    }
        except Exception as e:
            return {"error": str(e)}
    
    def _calculate_valid_days(self, not_after: str) -> int:
        """Calculate days until certificate expires"""
        try:
            from datetime import datetime
            expiry_date = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
            days_left = (expiry_date - datetime.now()).days
            return max(0, days_left)
        except:
            return 0
    
    def _is_certificate_valid(self, not_after: str) -> bool:
        """Check if certificate is still valid"""
        return self._calculate_valid_days(not_after) > 0
    
    def _analyze_sitemap_content(self, content: str, sitemap_url: str) -> Dict[str, Any]:
        """Analyze sitemap XML content"""
        try:
            import xml.etree.ElementTree as ET
            
            root = ET.fromstring(content)
            
            # Handle different namespaces
            namespaces = {
                'sitemap': 'http://www.sitemaps.org/schemas/sitemap/0.9',
                'image': 'http://www.google.com/schemas/sitemap-image/1.1'
            }
            
            if root.tag.endswith('sitemapindex'):
                # Sitemap index
                sitemaps = []
                for sitemap in root.findall('sitemap:sitemap', namespaces):
                    loc = sitemap.find('sitemap:loc', namespaces)
                    lastmod = sitemap.find('sitemap:lastmod', namespaces)
                    sitemaps.append({
                        "loc": loc.text if loc is not None else "",
                        "lastmod": lastmod.text if lastmod is not None else ""
                    })
                return {
                    "type": "sitemapindex",
                    "sitemaps": sitemaps,
                    "count": len(sitemaps)
                }
            else:
                # URL sitemap
                urls = []
                for url in root.findall('sitemap:url', namespaces):
                    loc = url.find('sitemap:loc', namespaces)
                    lastmod = url.find('sitemap:lastmod', namespaces)
                    changefreq = url.find('sitemap:changefreq', namespaces)
                    priority = url.find('sitemap:priority', namespaces)
                    
                    urls.append({
                        "loc": loc.text if loc is not None else "",
                        "lastmod": lastmod.text if lastmod is not None else "",
                        "changefreq": changefreq.text if changefreq is not None else "",
                        "priority": priority.text if priority is not None else ""
                    })
                
                return {
                    "type": "urlset",
                    "urls": urls,
                    "count": len(urls)
                }
                
        except Exception as e:
            return {"error": str(e), "type": "unknown"}
    
    def check_broken_links(self, base_url: str, content: str) -> List[str]:
        """Check for broken links in the content"""
        import requests
        from urllib.parse import urljoin, urlparse
        
        soup = BeautifulSoup(content, 'html.parser')
        broken_links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href'].strip()
            
            # Skip anchors and javascript links
            if href.startswith('#') or href.startswith('javascript:'):
                continue
            
            # Convert relative URLs to absolute
            if href.startswith('/'):
                full_url = urljoin(base_url, href)
            elif not href.startswith('http'):
                full_url = urljoin(base_url, href)
            else:
                full_url = href
            
            try:
                response = requests.head(full_url, timeout=5, allow_redirects=True)
                if response.status_code >= 400:
                    broken_links.append(f"Link '{href}' returns {response.status_code} error")
            except requests.RequestException:
                broken_links.append(f"Link '{href}' is unreachable")
        
        return broken_links
    
    def _parse_robots_txt(self, content: str) -> List[Dict[str, Any]]:
        """Parse robots.txt content into directives"""
        directives = []
        current_user_agent = None
        
        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            if ':' in line:
                parts = line.split(':', 1)
                directive = parts[0].strip().lower()
                value = parts[1].strip()
                
                if directive == 'user-agent':
                    current_user_agent = value
                    directives.append({
                        "type": "user-agent",
                        "value": value,
                        "line": line
                    })
                elif current_user_agent:
                    directives.append({
                        "type": directive,
                        "value": value,
                        "user_agent": current_user_agent,
                        "line": line
                    })
        
        return directives
