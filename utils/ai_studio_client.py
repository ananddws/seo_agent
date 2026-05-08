import google.generativeai as genai
from typing import Dict, Any, Optional
import json
import time
from config import Config

class AIStudioClient:
    def __init__(self):
        if not Config.AI_STUDIO_API_KEY:
            raise ValueError("AI Studio API key is required")
        
        genai.configure(api_key=Config.AI_STUDIO_API_KEY)
        self.model = genai.GenerativeModel(Config.AI_STUDIO_MODEL)
        
    def generate_seo_analysis(self, prompt: str, content: str) -> Dict[str, Any]:
        """Generate SEO analysis using AI Studio"""
        try:
            full_prompt = f"""
            You are an expert SEO analyst. Analyze the following web content and provide comprehensive SEO analysis.

            Content to analyze:
            {content}

            Analysis request:
            {prompt}

            Please provide your response in JSON format with the following structure:
            {{
                "technical_seo_analysis": {{
                    "page_speed": {{"score": 0-100, "specific_issues": ["Image 'logo.png' is 2.5MB and needs compression", "CSS file 'style.css' is render-blocking"]}},
                    "mobile_responsiveness": {{"score": 0-100, "specific_issues": ["Element '.sidebar' not responsive on screens < 768px"]}},
                    "ssl_security": {{"secure": true/false, "certificate_info": "", "specific_issues": ["SSL certificate expires in 15 days"]}},
                    "sitemap_status": {{"found": true/false, "url": "", "specific_issues": ["Sitemap missing /about-us page"]}},
                    "robots_txt": {{"found": true/false, "content": "", "specific_issues": ["robots.txt disallows /admin but should allow /admin/login"]}},
                    "broken_links": ["https://example.com/broken-link", "https://example.com/404-page"],
                    "missing_alt_tags": ["Image 'product1.jpg' missing alt tag", "Image 'banner.png' missing alt tag"]
                }},
                "onpage_seo_analysis": {{
                    "title_tag": {{"present": true/false, "length": 0, "optimized": true/false, "specific_issues": ["Title tag is 80 characters (should be 50-60)"]}},
                    "meta_description": {{"present": true/false, "length": 0, "optimized": true/false, "specific_issues": ["Meta description is 180 characters (will be truncated)"]}},
                    "header_tags": {{"h1_count": 0, "h2_count": 0, "specific_issues": ["Found 2 H1 tags: 'Welcome' and 'Products' (should have only 1)"], "duplicate_h1s": ["Welcome", "Products"]}},
                    "keyword_analysis": {{"primary_keywords": [], "density": 0, "specific_issues": ["Keyword 'laptop' density is 8% (too high, should be 2-3%)"]}},
                    "internal_links": {{"count": 0, "specific_issues": ["Link '/contact-us' returns 404 error", "Link '/about' has no descriptive anchor text"]}},
                    "missing_meta_tags": ["Missing meta viewport tag", "Missing meta robots tag"]
                }},
                "specific_findings": [
                    "Image 'hero-banner.jpg' (src='/images/hero-banner.jpg') missing alt tag",
                    "Found 2 H1 tags on page: '<h1>Welcome</h1>' and '<h1>Products</h1>'",
                    "Link 'https://example.com/old-page' returns 404 error",
                    "Meta description is 185 characters (will be truncated in search results)",
                    "CSS file '/styles/main.css' is render-blocking"
                ],
                "recommendations": ["actionable recommendation 1", "actionable recommendation 2"],
                "overall_score": 0-100,
                "priority_issues": ["critical issue 1", "critical issue 2"]
            }}
            """
            
            response = self.model.generate_content(full_prompt)
            
            # Parse JSON response
            try:
                analysis_data = json.loads(response.text)
                return analysis_data
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON from response
                text = response.text
                if "```json" in text:
                    json_start = text.find("```json") + 7
                    json_end = text.find("```", json_start)
                    json_text = text[json_start:json_end].strip()
                    return json.loads(json_text)
                else:
                    raise ValueError("Could not parse JSON response from AI Studio")
                    
        except Exception as e:
            return {
                "error": str(e),
                "technical_seo_analysis": {},
                "onpage_seo_analysis": {},
                "recommendations": ["Error occurred during analysis"],
                "overall_score": 0,
                "priority_issues": [f"Analysis failed: {str(e)}"]
            }
    
    def generate_technical_seo_prompt(self, url: str, page_content: str) -> str:
        """Generate prompt for technical SEO analysis"""
        return f"""
        Analyze the technical SEO aspects of this webpage from {url}.
        
        Focus on:
        1. Page speed and performance metrics
        2. Mobile responsiveness and viewport configuration
        3. SSL certificate and security implementation
        4. Sitemap availability and structure
        5. Robots.txt configuration and directives
        
        Provide specific, actionable recommendations for each area.
        """
    
    def generate_onpage_seo_prompt(self, url: str, page_content: str) -> str:
        """Generate prompt for on-page SEO analysis"""
        return f"""
        Analyze the on-page SEO elements of this webpage from {url}.
        
        Focus on:
        1. Title tag optimization and length
        2. Meta description quality and length
        3. Header tag structure (H1, H2, H3 hierarchy)
        4. Keyword usage and density
        5. Internal linking structure and anchor text optimization
        
        Provide specific recommendations for improving on-page SEO.
        """
