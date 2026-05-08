import pandas as pd
from typing import Dict, Any, List
import os
from datetime import datetime
from tools.planner import Planner, TaskStatus
from agents.validator import Validator
from utils.ai_studio_client import AIStudioClient
from config import Config

class PlannerAgent:
    def __init__(self):
        self.planner = Planner()
        self.validator = Validator()
        self.ai_client = AIStudioClient()
        self.results = {}
        # Import InputHandler to avoid circular imports
        from handlers.input_handler import InputHandler
        self.input_handler = InputHandler()
        
    def execute_seo_analysis(self, input_type: str, input_source: str, analysis_type: str = "full") -> Dict[str, Any]:
        """Execute complete SEO analysis with Excel output (URL only)"""
        try:
            # Validate input type
            if input_type != "url":
                raise ValueError("Only URL input is supported")
            
            # Create analysis plan
            if analysis_type == "full":
                tasks = self.planner.create_seo_analysis_plan(input_type, input_source)
            elif analysis_type == "technical":
                tasks = self.planner.create_technical_seo_plan(input_type, input_source)
            elif analysis_type == "onpage":
                tasks = self.planner.create_onpage_seo_plan(input_type, input_source)
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
            
            # Write initial plan to Excel
            self._write_plan_to_excel()
            
            # Execute tasks
            execution_results = self._execute_tasks(input_type, input_source, analysis_type)
            
            # Write final results to Excel
            self._write_results_to_excel(execution_results)
            
            return {
                "success": True,
                "excel_file": Config.EXCEL_FILENAME,
                "task_summary": self.planner.get_task_summary(),
                "results": execution_results
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "task_summary": self.planner.get_task_summary()
            }
    
    def _execute_tasks(self, input_type: str, input_source: str, analysis_type: str) -> Dict[str, Any]:
        """Execute all planned tasks (URL only)"""
        execution_results = {}
        
        # Execute input processing
        input_data = self._process_input(input_type, input_source)
        self.planner.update_task_status("input_processing", TaskStatus.DONE)
        execution_results["input_processing"] = input_data
        
        # Execute technical SEO analysis
        if analysis_type in ["full", "technical"]:
            tech_analysis = self._perform_technical_seo_analysis(input_data)
            self.planner.update_task_status("technical_seo_analysis", TaskStatus.DONE)
            execution_results["technical_seo_analysis"] = tech_analysis
        
        # Execute on-page SEO analysis
        if analysis_type in ["full", "onpage"]:
            onpage_analysis = self._perform_onpage_seo_analysis(input_data)
            self.planner.update_task_status("onpage_seo_analysis", TaskStatus.DONE)
            execution_results["onpage_seo_analysis"] = onpage_analysis
        
        # Validate results
        validation_results = self._validate_results(execution_results)
        self.planner.update_task_status("validation", TaskStatus.DONE)
        execution_results["validation"] = validation_results
        
        # Generate report
        report = self._generate_report(execution_results)
        self.planner.update_task_status("report_generation", TaskStatus.DONE)
        execution_results["report_generation"] = report
        
        return execution_results
    
    def _process_input(self, input_type: str, input_source: str) -> Dict[str, Any]:
        """Process input using enhanced input handler"""
        try:
            # Check if this is a site-wide analysis that was already processed
            # by checking if input_source is a dict (already processed) vs string (needs processing)
            if isinstance(input_source, dict) and input_source.get("site_analysis", False):
                print("📋 Using already crawled site data for analysis...")
                return input_source
            else:
                print("🔍 Processing new input for site analysis...")
                return self.input_handler.process_input(input_type, input_source)
        except Exception as e:
            raise Exception(f"Failed to process {input_type} input: {str(e)}")
    
    def _perform_technical_seo_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform technical SEO analysis using AI Studio"""
        if not input_data:
            raise Exception("No input data available for technical SEO analysis")
        
        if input_data.get("site_analysis", False):
            # Site-wide analysis - analyze each page
            analyses = []
            pages = input_data.get("pages", [])
            print(f"🔧 Performing technical SEO analysis on {len(pages)} pages...")
            
            for i, page_data in enumerate(pages, 1):
                print(f"   Analyzing page {i}/{len(pages)}: {page_data['url']}")
                prompt = self.ai_client.generate_technical_seo_prompt(page_data["url"], page_data["content"])
                analysis = self.ai_client.generate_seo_analysis(prompt, page_data["content"])
                analyses.append({
                    "file": page_data["url"],
                    "analysis": analysis
                })
            analysis = {"multiple_files": analyses}
        elif "url" in input_data:
            # Single URL analysis
            prompt = self.ai_client.generate_technical_seo_prompt(input_data["url"], input_data["content"])
            analysis = self.ai_client.generate_seo_analysis(prompt, input_data["content"])
        elif "crawled_pages" in input_data:
            # Legacy multiple pages analysis
            analyses = []
            for page_data in input_data["crawled_pages"]:
                prompt = self.ai_client.generate_technical_seo_prompt(page_data["url"], page_data["content"])
                analysis = self.ai_client.generate_seo_analysis(prompt, page_data["content"])
                analyses.append({
                    "file": page_data["url"],
                    "analysis": analysis
                })
            analysis = {"multiple_files": analyses}
        else:
            raise ValueError("Only URL input is supported for technical SEO analysis")
        
        return analysis
    
    def _perform_onpage_seo_analysis(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform on-page SEO analysis using AI Studio"""
        if not input_data:
            raise Exception("No input data available for on-page SEO analysis")
        
        if input_data.get("site_analysis", False):
            # Site-wide analysis - analyze each page
            analyses = []
            pages = input_data.get("pages", [])
            print(f"📝 Performing on-page SEO analysis on {len(pages)} pages...")
            
            for i, page_data in enumerate(pages, 1):
                print(f"   Analyzing page {i}/{len(pages)}: {page_data['url']}")
                prompt = self.ai_client.generate_onpage_seo_prompt(page_data["url"], page_data["content"])
                analysis = self.ai_client.generate_seo_analysis(prompt, page_data["content"])
                analyses.append({
                    "file": page_data["url"],
                    "analysis": analysis
                })
            analysis = {"multiple_files": analyses}
        elif "url" in input_data:
            # Single URL analysis
            prompt = self.ai_client.generate_onpage_seo_prompt(input_data["url"], input_data["content"])
            analysis = self.ai_client.generate_seo_analysis(prompt, input_data["content"])
        elif "crawled_pages" in input_data:
            # Legacy multiple pages analysis
            analyses = []
            for page_data in input_data["crawled_pages"]:
                prompt = self.ai_client.generate_onpage_seo_prompt(page_data["url"], page_data["content"])
                analysis = self.ai_client.generate_seo_analysis(prompt, page_data["content"])
                analyses.append({
                    "file": page_data["url"],
                    "analysis": analysis
                })
            analysis = {"multiple_files": analyses}
        else:
            raise ValueError("Only URL input is supported for on-page SEO analysis")
        
        return analysis
    
    def _validate_results(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Validate AI Studio responses"""
        validation_results = {}
        
        # Validate technical SEO analysis
        if "technical_seo_analysis" in results:
            tech_analysis = results["technical_seo_analysis"]
            if "multiple_files" in tech_analysis:
                tech_validations = []
                for file_analysis in tech_analysis["multiple_files"]:
                    validation = self.validator.validate_response(file_analysis["analysis"])
                    tech_validations.append({
                        "file": file_analysis["file"],
                        "analysis": file_analysis["analysis"],
                        "validation": validation
                    })
                validation_results["technical_seo"] = tech_validations
            else:
                validation = self.validator.validate_response(tech_analysis)
                validation_results["technical_seo"] = {
                    "analysis": tech_analysis,
                    "validation": validation
                }
        
        # Validate on-page SEO analysis
        if "onpage_seo_analysis" in results:
            onpage_analysis = results["onpage_seo_analysis"]
            if "multiple_files" in onpage_analysis:
                onpage_validations = []
                for file_analysis in onpage_analysis["multiple_files"]:
                    validation = self.validator.validate_response(file_analysis["analysis"])
                    onpage_validations.append({
                        "file": file_analysis["file"],
                        "analysis": file_analysis["analysis"],
                        "validation": validation
                    })
                validation_results["onpage_seo"] = onpage_validations
            else:
                validation = self.validator.validate_response(onpage_analysis)
                validation_results["onpage_seo"] = {
                    "analysis": onpage_analysis,
                    "validation": validation
                }
        
        return validation_results
    
    def _generate_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate final report"""
        return {
            "report_generated": True,
            "timestamp": datetime.now().isoformat(),
            "summary": self._generate_summary(results)
        }
    
    def _generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate analysis summary"""
        summary = {
            "total_files_analyzed": 0,
            "average_technical_score": 0,
            "average_onpage_score": 0,
            "critical_issues": [],
            "recommendations_count": 0
        }
        
        # Process technical SEO results
        if "technical_seo_analysis" in results:
            tech_analysis = results["technical_seo_analysis"]
            if "multiple_files" in tech_analysis:
                summary["total_files_analyzed"] = len(tech_analysis["multiple_files"])
                scores = []
                for file_analysis in tech_analysis["multiple_files"]:
                    analysis = file_analysis["analysis"]
                    if "overall_score" in analysis:
                        scores.append(analysis["overall_score"])
                    if "priority_issues" in analysis:
                        summary["critical_issues"].extend(analysis["priority_issues"])
                if scores:
                    summary["average_technical_score"] = sum(scores) / len(scores)
            else:
                summary["total_files_analyzed"] = 1
                if "overall_score" in tech_analysis:
                    summary["average_technical_score"] = tech_analysis["overall_score"]
                if "priority_issues" in tech_analysis:
                    summary["critical_issues"].extend(tech_analysis["priority_issues"])
        
        # Process on-page SEO results
        if "onpage_seo_analysis" in results:
            onpage_analysis = results["onpage_seo_analysis"]
            if "multiple_files" in onpage_analysis:
                scores = []
                for file_analysis in onpage_analysis["multiple_files"]:
                    analysis = file_analysis["analysis"]
                    if "overall_score" in analysis:
                        scores.append(analysis["overall_score"])
                    if "recommendations" in analysis:
                        summary["recommendations_count"] += len(analysis["recommendations"])
                if scores:
                    summary["average_onpage_score"] = sum(scores) / len(scores)
            else:
                if "overall_score" in onpage_analysis:
                    summary["average_onpage_score"] = onpage_analysis["overall_score"]
                if "recommendations" in onpage_analysis:
                    summary["recommendations_count"] = len(onpage_analysis["recommendations"])
        
        return summary
    
    def _write_plan_to_excel(self) -> None:
        """Write current task plan to Excel"""
        task_summary = self.planner.get_task_summary()
        
        # Create DataFrame for tasks
        tasks_data = []
        for task_id, task_info in task_summary["tasks"].items():
            tasks_data.append({
                "Task ID": task_id,
                "Task Name": task_info["name"],
                "Status": task_info["status"],
                "Priority": task_info["priority"],
                "Estimated Time (min)": task_info["estimated_time"],
                "Actual Time (min)": task_info["actual_time"],
                "Error": task_info.get("error", "")
            })
        
        df_tasks = pd.DataFrame(tasks_data)
        
        # Write to Excel
        with pd.ExcelWriter(Config.EXCEL_FILENAME, engine='openpyxl') as writer:
            df_tasks.to_excel(writer, sheet_name='Task Plan', index=False)
            
            # Add summary sheet
            summary_data = {
                "Metric": ["Total Tasks", "Pending", "In Progress", "Done", "Failed", "Estimated Total Time", "Actual Total Time"],
                "Value": [
                    task_summary["total_tasks"],
                    task_summary["status_counts"]["Pending"],
                    task_summary["status_counts"]["In Progress"],
                    task_summary["status_counts"]["Done"],
                    task_summary["status_counts"]["Failed"],
                    task_summary["estimated_time"],
                    task_summary["actual_time"]
                ]
            }
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
    
    def _write_results_to_excel(self, results: Dict[str, Any]) -> None:
        """Write final results to Excel"""
        # This will be called after all tasks are complete
        # Results are already being written during task execution
        pass
    
    def _get_meta_description(self, soup) -> str:
        """Extract meta description from BeautifulSoup object"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        return meta_desc['content'] if meta_desc else ""
    
    def _get_headers(self, soup) -> Dict[str, List[str]]:
        """Extract all header tags"""
        headers = {"h1": [], "h2": [], "h3": [], "h4": [], "h5": [], "h6": []}
        for level in headers.keys():
            for header in soup.find_all(level):
                headers[level].append(header.get_text().strip())
        return headers
    
    def _get_links(self, soup) -> List[Dict[str, str]]:
        """Extract all links"""
        links = []
        for link in soup.find_all('a', href=True):
            links.append({
                "url": link['href'],
                "text": link.get_text().strip()
            })
        return links
    
    def _get_images(self, soup) -> List[Dict[str, str]]:
        """Extract all images"""
        images = []
        for img in soup.find_all('img'):
            images.append({
                "src": img.get('src', ''),
                "alt": img.get('alt', ''),
                "title": img.get('title', '')
            })
        return images
