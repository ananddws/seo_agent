from typing import Dict, Any, List
from tools.registry import ToolRegistry
from tools.planner import Planner
from agents.planner_agent import PlannerAgent
from agents.validator import Validator
from handlers.input_handler import InputHandler
from tools.technical_seo import TechnicalSEOTools
from tools.onpage_seo import OnPageSEOTools
from utils.ai_studio_client import AIStudioClient
from config import Config

class SEOAgent:
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.planner_agent = PlannerAgent()
        self.validator = Validator()
        self.input_handler = InputHandler()
        self.technical_seo_tools = TechnicalSEOTools()
        self.onpage_seo_tools = OnPageSEOTools()
        self.ai_client = AIStudioClient()
        
        # Register tools
        self._register_tools()
    
    def _register_tools(self):
        """Register all SEO tools in the function-based registry"""
        
        # Register handlers for each tool
        self.tool_registry.register_handler("process_input", self.input_handler.process_input)
        
        # Technical SEO tools
        self.tool_registry.register_handler("analyze_page_speed", self.technical_seo_tools.analyze_page_speed)
        self.tool_registry.register_handler("analyze_mobile_responsiveness", self.technical_seo_tools.analyze_mobile_responsiveness)
        self.tool_registry.register_handler("analyze_ssl_security", self.technical_seo_tools.analyze_ssl_security)
        self.tool_registry.register_handler("analyze_sitemap", self.technical_seo_tools.analyze_sitemap)
        self.tool_registry.register_handler("analyze_robots_txt", self.technical_seo_tools.analyze_robots_txt)
        
        # On-Page SEO tools
        self.tool_registry.register_handler("analyze_title_tag", self.onpage_seo_tools.analyze_title_tag)
        self.tool_registry.register_handler("analyze_meta_description", self.onpage_seo_tools.analyze_meta_description)
        self.tool_registry.register_handler("analyze_header_tags", self.onpage_seo_tools.analyze_header_tags)
        self.tool_registry.register_handler("analyze_keyword_usage", self.onpage_seo_tools.analyze_keyword_usage)
        self.tool_registry.register_handler("analyze_internal_links", self.onpage_seo_tools.analyze_internal_links)
        
        # Validator tool
        self.tool_registry.register_handler("validate_response", self.validator.validate_response)
    
    def analyze_seo(self, input_type: str, input_source: str, analysis_type: str = "full", target_keywords: List[str] = None) -> Dict[str, Any]:
        """
        Main SEO analysis method
        
        Args:
            input_type: 'url' only
            input_source: URL
            analysis_type: 'full', 'technical', or 'onpage'
            target_keywords: List of target keywords for analysis
        
        Returns:
            Complete SEO analysis results
        """
        try:
            # Validate configuration
            Config.validate_config()
            
            # Process input
            input_data = self.input_handler.process_input(input_type, input_source)
            
            # Execute analysis using planner agent (pass already processed data to avoid re-crawling)
            results = self.planner_agent.execute_seo_analysis(input_type, input_data, analysis_type)
            
            # Add tool registry info
            results["tool_registry_info"] = self.tool_registry.get_tool_info()
            
            return results
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tool_registry_info": self.tool_registry.get_tool_info()
            }
    
    def get_available_tools(self) -> Dict[str, Any]:
        """Get information about available tools"""
        return self.tool_registry.get_tool_info()
    
    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a specific tool"""
        try:
            return self.tool_registry.execute_tool(tool_name, **kwargs)
        except Exception as e:
            return {"error": str(e)}
    
    def analyze_single_url(self, url: str, target_keywords: List[str] = None) -> Dict[str, Any]:
        """Analyze a single URL for SEO"""
        return self.analyze_seo("url", url, "full", target_keywords)
    
    def technical_seo_only(self, input_type: str, input_source: str) -> Dict[str, Any]:
        """Perform technical SEO analysis only"""
        return self.analyze_seo(input_type, input_source, "technical")
    
    def onpage_seo_only(self, input_type: str, input_source: str, target_keywords: List[str] = None) -> Dict[str, Any]:
        """Perform on-page SEO analysis only"""
        return self.analyze_seo(input_type, input_source, "onpage", target_keywords)
    
    def get_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Get a summary of analysis results"""
        if not results.get("success", False):
            return {
                "status": "failed",
                "error": results.get("error", "Unknown error"),
                "summary": "Analysis failed to complete"
            }
        
        task_summary = results.get("task_summary", {})
        analysis_results = results.get("results", {})
        
        summary = {
            "status": "completed",
            "excel_file": results.get("excel_file"),
            "total_tasks": task_summary.get("total_tasks", 0),
            "completed_tasks": task_summary.get("status_counts", {}).get("Done", 0),
            "failed_tasks": task_summary.get("status_counts", {}).get("Failed", 0),
            "analysis_type": "full",
            "input_processed": True
        }
        
        # Add specific analysis summaries if available
        if "validation" in analysis_results:
            validation_results = analysis_results["validation"]
            
            # Process validation results
            if "technical_seo" in validation_results:
                tech_validation = validation_results["technical_seo"]
                if isinstance(tech_validation, list):
                    summary["technical_seo_validations"] = len(tech_validation)
                    if tech_validation:
                        # Extract actual SEO analysis scores instead of validation quality scores
                        scores = []
                        for v in tech_validation:
                            # Try to get the actual SEO analysis score
                            if "analysis" in v and "overall_score" in v["analysis"]:
                                scores.append(v["analysis"]["overall_score"])
                            elif "validation" in v:
                                scores.append(v["validation"].get("quality_score", 0))
                            else:
                                scores.append(0)
                        summary["technical_seo_avg_score"] = sum(scores) / len(scores)
                    else:
                        summary["technical_seo_avg_score"] = 0
                else:
                    # Try to get actual SEO analysis score first, fallback to validation quality score
                    if "analysis" in tech_validation and "overall_score" in tech_validation["analysis"]:
                        summary["technical_seo_validation"] = tech_validation["analysis"]["overall_score"]
                    else:
                        summary["technical_seo_validation"] = tech_validation.get("quality_score", 0)
            
            if "onpage_seo" in validation_results:
                onpage_validation = validation_results["onpage_seo"]
                if isinstance(onpage_validation, list):
                    summary["onpage_seo_validations"] = len(onpage_validation)
                    if onpage_validation:
                        # Extract actual SEO analysis scores instead of validation quality scores
                        scores = []
                        for v in onpage_validation:
                            # Try to get the actual SEO analysis score
                            if "analysis" in v and "overall_score" in v["analysis"]:
                                scores.append(v["analysis"]["overall_score"])
                            elif "validation" in v:
                                scores.append(v["validation"].get("quality_score", 0))
                            else:
                                scores.append(0)
                        summary["onpage_seo_avg_score"] = sum(scores) / len(scores)
                    else:
                        summary["onpage_seo_avg_score"] = 0
                else:
                    # Try to get actual SEO analysis score first, fallback to validation quality score
                    if "analysis" in onpage_validation and "overall_score" in onpage_validation["analysis"]:
                        summary["onpage_seo_validation"] = onpage_validation["analysis"]["overall_score"]
                    else:
                        summary["onpage_seo_validation"] = onpage_validation.get("quality_score", 0)
        
        # Also try to get scores directly from analysis results
        if "technical_seo_analysis" in analysis_results:
            tech_analysis = analysis_results["technical_seo_analysis"]
            if "overall_score" in tech_analysis:
                if "technical_seo_validation" not in summary:
                    summary["technical_seo_validation"] = tech_analysis["overall_score"]
                elif "technical_seo_avg_score" not in summary:
                    summary["technical_seo_avg_score"] = tech_analysis["overall_score"]
        
        if "onpage_seo_analysis" in analysis_results:
            onpage_analysis = analysis_results["onpage_seo_analysis"]
            if "overall_score" in onpage_analysis:
                if "onpage_seo_validation" not in summary:
                    summary["onpage_seo_validation"] = onpage_analysis["overall_score"]
                elif "onpage_seo_avg_score" not in summary:
                    summary["onpage_seo_avg_score"] = onpage_analysis["overall_score"]
        
        return summary
