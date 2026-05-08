from typing import Dict, Any, List
from bs4 import BeautifulSoup
import re
from utils.ai_studio_client import AIStudioClient

class OnPageSEOTools:
    def __init__(self):
        self.ai_client = AIStudioClient()
    
    def analyze_title_tag(self, content: str, url: str = "") -> Dict[str, Any]:
        """Analyze title tag optimization"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            title_tag = soup.find('title')
            
            if not title_tag:
                return {
                    "present": False,
                    "score": 0,
                    "issues": ["Missing title tag"],
                    "recommendations": ["Add a descriptive title tag (50-60 characters)"]
                }
            
            title_text = title_tag.get_text().strip()
            
            # Basic analysis
            analysis = {
                "present": True,
                "title": title_text,
                "length": len(title_text),
                "word_count": len(title_text.split()),
                "has_keywords": False,
                "optimization_score": 0
            }
            
            # Create prompt for AI Studio analysis
            # Extract specific on-page issues first
            soup = BeautifulSoup(content, 'html.parser')
            specific_issues = []
            
            # Check H1 tags specifically
            h1_tags = soup.find_all('h1')
            if len(h1_tags) > 1:
                h1_texts = [h1.get_text().strip() for h1 in h1_tags]
                specific_issues.append(f"Found {len(h1_tags)} H1 tags: {', '.join(h1_texts)}")
            elif len(h1_tags) == 0:
                specific_issues.append("No H1 tag found on page")
            
            # Check title tag specifics
            if len(title_text) > 60:
                specific_issues.append(f"Title tag is {len(title_text)} characters (should be 50-60)")
            elif len(title_text) < 30:
                specific_issues.append(f"Title tag is only {len(title_text)} characters (should be 50-60)")
            
            prompt = f"""
            Analyze the title tag optimization for this webpage: {url}
            
            Title tag: "{title_text}"
            Length: {len(title_text)} characters
            Word count: {len(title_text.split())}
            
            SPECIFIC ISSUES ALREADY IDENTIFIED:
            {chr(10).join(specific_issues) if specific_issues else "No specific issues identified"}
            
            Content to analyze:
            {content[:3000]}
            
            Please provide SPECIFIC findings:
            1. Title tag optimization score (0-100)
            2. List exact issues with character counts
            3. For H1 issues, list the exact H1 tags found
            4. Include the exact title tag content
            5. Provide specific character count issues
            
            Focus on SPECIFIC findings like:
            - "Title tag is 75 characters (should be 50-60)"
            - "Found 2 H1 tags: 'Welcome' and 'Products'"
            - "Title tag missing primary keyword"
            """
            
            ai_analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            analysis.update({
                "ai_analysis": ai_analysis,
                "score": ai_analysis.get("overall_score", 0),
                "issues": ai_analysis.get("priority_issues", []),
                "recommendations": ai_analysis.get("recommendations", [])
            })
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Title tag analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_meta_description(self, content: str, url: str = "") -> Dict[str, Any]:
        """Analyze meta description optimization"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            
            if not meta_desc:
                meta_desc = soup.find('meta', attrs={'property': 'og:description'})
            
            if not meta_desc:
                return {
                    "present": False,
                    "score": 0,
                    "issues": ["Missing meta description"],
                    "recommendations": ["Add a compelling meta description (150-160 characters)"]
                }
            
            desc_text = meta_desc.get('content', '').strip()
            
            analysis = {
                "present": True,
                "description": desc_text,
                "length": len(desc_text),
                "word_count": len(desc_text.split()),
                "has_call_to_action": False
            }
            
            prompt = f"""
            Analyze the meta description optimization for this webpage: {url}
            
            Meta description: "{desc_text}"
            Length: {len(desc_text)} characters
            Word count: {len(desc_text.split())}
            
            Content to analyze:
            {content[:3000]}
            
            Please provide:
            1. Meta description optimization score (0-100)
            2. Issues found with the description
            3. Specific recommendations for improvement
            
            Focus on:
            - Description length (ideal: 150-160 characters)
            - Keyword relevance and natural inclusion
            - Compelling call-to-action
            - Click-through rate optimization
            - Uniqueness and accuracy
            - Avoidance of keyword stuffing
            """
            
            ai_analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            analysis.update({
                "ai_analysis": ai_analysis,
                "score": ai_analysis.get("overall_score", 0),
                "issues": ai_analysis.get("priority_issues", []),
                "recommendations": ai_analysis.get("recommendations", [])
            })
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Meta description analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_header_tags(self, content: str, url: str = "") -> Dict[str, Any]:
        """Analyze header tag structure"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            headers = {
                "h1": [],
                "h2": [],
                "h3": [],
                "h4": [],
                "h5": [],
                "h6": []
            }
            
            for level in headers.keys():
                for header in soup.find_all(level):
                    text = header.get_text().strip()
                    if text:
                        headers[level].append(text)
            
            analysis = {
                "h1_count": len(headers["h1"]),
                "h2_count": len(headers["h2"]),
                "h3_count": len(headers["h3"]),
                "h4_count": len(headers["h4"]),
                "h5_count": len(headers["h5"]),
                "h6_count": len(headers["h6"]),
                "headers": headers,
                "total_headers": sum(len(headers[level]) for level in headers),
                "structure_issues": []
            }
            
            # Check for structure issues
            if len(headers["h1"]) == 0:
                analysis["structure_issues"].append("No H1 tag found")
            elif len(headers["h1"]) > 1:
                analysis["structure_issues"].append("Multiple H1 tags found (should have only one)")
            
            if len(headers["h2"]) == 0:
                analysis["structure_issues"].append("No H2 tags found")
            
            # Create specific H1 findings
            specific_findings = []
            if len(headers["h1"]) == 0:
                specific_findings.append("No H1 tag found on page")
            elif len(headers["h1"]) == 1:
                specific_findings.append(f"Single H1 tag found: '{headers['h1'][0]}'")
            elif len(headers["h1"]) > 1:
                h1_list = "', '".join(headers["h1"][:3])
                specific_findings.append(f"Found {len(headers['h1'])} H1 tags: '{h1_list}'")
            
            if len(headers["h2"]) == 0:
                specific_findings.append("No H2 tags found on page")
            
            prompt = f"""
            Analyze the header tag structure for this webpage: {url}
            
            Header structure:
            - H1: {len(headers["h1"])} tags
            - H2: {len(headers["h2"])} tags
            - H3: {len(headers["h3"])} tags
            - H4: {len(headers["h4"])} tags
            - H5: {len(headers["h5"])} tags
            - H6: {len(headers["h6"])} tags
            
            SPECIFIC FINDINGS ALREADY IDENTIFIED:
            {chr(10).join(specific_findings)}
            
            H1 content: {headers["h1"]}
            H2 content: {headers["h2"][:5]}
            
            Content to analyze:
            {content[:3000]}
            
            Please provide SPECIFIC findings:
            1. Header structure optimization score (0-100)
            2. List exact H1 tags found
            3. For multiple H1s, list each one specifically
            4. Include missing header levels
            5. Provide specific hierarchy issues
            
            Focus on SPECIFIC findings like:
            - "Found 2 H1 tags: 'Welcome' and 'Products'"
            - "Missing H2 tags on page"
            - "H1 should be 'Main Topic' not 'Welcome'"
            """
            
            ai_analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            analysis.update({
                "ai_analysis": ai_analysis,
                "score": ai_analysis.get("overall_score", 0),
                "issues": ai_analysis.get("priority_issues", []),
                "recommendations": ai_analysis.get("recommendations", [])
            })
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Header tag analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_keyword_usage(self, content: str, url: str = "", target_keywords: List[str] = None) -> Dict[str, Any]:
        """Analyze keyword usage and density"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract text content
            for script in soup(["script", "style"]):
                script.decompose()
            
            text_content = soup.get_text(separator=' ', strip=True)
            words = text_content.lower().split()
            total_words = len(words)
            
            # If target keywords provided, analyze them
            if target_keywords:
                keyword_analysis = {}
                for keyword in target_keywords:
                    keyword_lower = keyword.lower()
                    keyword_count = text_content.lower().count(keyword_lower)
                    density = (keyword_count / total_words * 100) if total_words > 0 else 0
                    
                    keyword_analysis[keyword] = {
                        "count": keyword_count,
                        "density": round(density, 2),
                        "in_title": keyword_lower in soup.title.get_text().lower() if soup.title else False,
                        "in_meta_description": keyword_lower in soup.find('meta', attrs={'name': 'description'}).get('content', '').lower() if soup.find('meta', attrs={'name': 'description'}) else False,
                        "in_h1": any(keyword_lower in h.get_text().lower() for h in soup.find_all('h1')),
                        "in_h2": any(keyword_lower in h.get_text().lower() for h in soup.find_all('h2'))
                    }
            else:
                # Extract potential keywords from content
                keyword_analysis = self._extract_keywords(text_content)
            
            analysis = {
                "total_words": total_words,
                "target_keywords": target_keywords or [],
                "keyword_analysis": keyword_analysis,
                "content_analysis": {
                    "unique_words": len(set(words)),
                    "avg_word_length": sum(len(word) for word in words) / len(words) if words else 0,
                    "readability_score": self._calculate_readability(text_content)
                }
            }
            
            prompt = f"""
            Analyze keyword usage and optimization for this webpage: {url}
            
            Target keywords: {target_keywords or "Auto-detected keywords"}
            Total words: {total_words}
            Keyword analysis: {keyword_analysis}
            
            Content to analyze:
            {content[:3000]}
            
            Please provide:
            1. Keyword optimization score (0-100)
            2. Issues with keyword usage
            3. Specific recommendations for improvement
            
            Focus on:
            - Keyword density and distribution
            - Keyword placement in important elements
            - Natural language usage vs keyword stuffing
            - Semantic keyword variations
            - Long-tail keyword opportunities
            - Content relevance and depth
            """
            
            ai_analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            analysis.update({
                "ai_analysis": ai_analysis,
                "score": ai_analysis.get("overall_score", 0),
                "issues": ai_analysis.get("priority_issues", []),
                "recommendations": ai_analysis.get("recommendations", [])
            })
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Keyword analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def analyze_internal_links(self, content: str, base_url: str = "") -> Dict[str, Any]:
        """Analyze internal linking structure"""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            links = []
            internal_links = []
            external_links = []
            
            for link in soup.find_all('a', href=True):
                href = link['href'].strip()
                text = link.get_text().strip()
                
                if not href or href.startswith('#'):
                    continue
                
                link_info = {
                    "url": href,
                    "text": text,
                    "title": link.get('title', ''),
                    "rel": link.get('rel', []),
                    "target": link.get('target', ''),
                    "is_nofollow": 'nofollow' in link.get('rel', [])
                }
                
                links.append(link_info)
                
                # Classify as internal or external
                if self._is_internal_link(href, base_url):
                    internal_links.append(link_info)
                else:
                    external_links.append(link_info)
            
            analysis = {
                "total_links": len(links),
                "internal_links": internal_links,
                "external_links": external_links,
                "internal_link_count": len(internal_links),
                "external_link_count": len(external_links),
                "nofollow_links": len([link for link in links if link["is_nofollow"]]),
                "anchor_text_analysis": self._analyze_anchor_text(internal_links),
                "link_distribution": self._analyze_link_distribution(internal_links)
            }
            
            prompt = f"""
            Analyze internal linking structure for this webpage: {base_url}
            
            Link statistics:
            - Total links: {len(links)}
            - Internal links: {len(internal_links)}
            - External links: {len(external_links)}
            - Nofollow links: {len([link for link in links if link['is_nofollow']])}
            
            Sample internal links: {internal_links[:5]}
            
            Content to analyze:
            {content[:3000]}
            
            Please provide:
            1. Internal linking optimization score (0-100)
            2. Issues with internal linking structure
            3. Specific recommendations for improvement
            
            Focus on:
            - Internal link quantity and quality
            - Anchor text optimization
            - Link distribution and hierarchy
            - Orphaned pages detection
            - Link juice flow
            - User navigation experience
            """
            
            ai_analysis = self.ai_client.generate_seo_analysis(prompt, content)
            
            analysis.update({
                "ai_analysis": ai_analysis,
                "score": ai_analysis.get("overall_score", 0),
                "issues": ai_analysis.get("priority_issues", []),
                "recommendations": ai_analysis.get("recommendations", [])
            })
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "score": 0,
                "issues": [f"Internal linking analysis failed: {str(e)}"],
                "recommendations": []
            }
    
    def _extract_keywords(self, text: str) -> Dict[str, Any]:
        """Extract potential keywords from text"""
        # Simple keyword extraction (could be enhanced with NLP)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = {}
        
        for word in words:
            if len(word) > 3:  # Filter out very short words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top keywords
        sorted_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "auto_detected": dict(sorted_keywords),
            "total_unique_words": len(word_freq),
            "most_frequent": sorted_keywords[0] if sorted_keywords else None
        }
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate basic readability score"""
        sentences = text.split('.')
        words = text.split()
        
        if len(sentences) == 0:
            return 0
        
        avg_sentence_length = len(words) / len(sentences)
        
        # Simple readability score (lower is better)
        readability = max(0, 100 - (avg_sentence_length * 2))
        return round(readability, 2)
    
    def _is_internal_link(self, href: str, base_url: str) -> bool:
        """Check if link is internal"""
        if not base_url:
            return not (href.startswith('http') or href.startswith('//'))
        
        if href.startswith('http') or href.startswith('//'):
            return base_url in href
        
        return True
    
    def _analyze_anchor_text(self, links: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze anchor text patterns"""
        anchor_texts = [link["text"] for link in links if link["text"]]
        
        return {
            "total_with_text": len(anchor_texts),
            "avg_anchor_length": sum(len(text) for text in anchor_texts) / len(anchor_texts) if anchor_texts else 0,
            "generic_anchors": len([text for text in anchor_texts if text.lower() in ["click here", "read more", "learn more", "here"]]),
            "keyword_anchors": len([text for text in anchor_texts if len(text.split()) > 1 and not text.lower() in ["click here", "read more", "learn more", "here"]])
        }
    
    def _analyze_link_distribution(self, links: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze link distribution patterns"""
        if not links:
            return {"distribution": "no_links"}
        
        # Group by URL patterns
        url_patterns = {}
        for link in links:
            url = link["url"]
            # Extract path pattern
            if '/' in url:
                path_parts = url.split('/')
                if len(path_parts) > 1:
                    pattern = path_parts[1]  # First directory
                else:
                    pattern = "root"
            else:
                pattern = "other"
            
            url_patterns[pattern] = url_patterns.get(pattern, 0) + 1
        
        return {
            "url_patterns": url_patterns,
            "most_linked_section": max(url_patterns.items(), key=lambda x: x[1])[0] if url_patterns else None,
            "link_diversity": len(url_patterns)
        }
