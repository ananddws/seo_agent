from typing import Dict, Any, List, Optional
from pydantic import BaseModel, ValidationError
import json
from config import Config

class SEOAnalysisResponse(BaseModel):
    technical_seo_analysis: Dict[str, Any]
    onpage_seo_analysis: Dict[str, Any]
    recommendations: List[str]
    overall_score: int
    priority_issues: List[str]

class Validator:
    def __init__(self):
        self.required_fields = Config.REQUIRED_SEO_FIELDS
        self.validation_rules = self._initialize_validation_rules()
    
    def _initialize_validation_rules(self) -> Dict[str, Any]:
        """Initialize validation rules for SEO analysis"""
        return {
            "technical_seo_analysis": {
                "required_subfields": ["page_speed", "mobile_responsiveness", "ssl_security", "sitemap_status", "robots_txt"],
                "score_range": (0, 100)
            },
            "onpage_seo_analysis": {
                "required_subfields": ["title_tag", "meta_description", "header_tags", "keyword_analysis", "internal_links"],
                "score_range": (0, 100)
            },
            "overall_score": {
                "range": (0, 100)
            }
        }
    
    def validate_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Validate AI Studio SEO analysis response"""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "missing_fields": [],
            "invalid_data": [],
            "quality_score": 0
        }
        
        try:
            # Check if response has error
            if "error" in response:
                validation_result["is_valid"] = False
                validation_result["errors"].append(f"AI Studio returned error: {response['error']}")
                return validation_result
            
            # Validate basic structure
            self._validate_basic_structure(response, validation_result)
            
            # Validate technical SEO analysis
            self._validate_technical_seo(response.get("technical_seo_analysis", {}), validation_result)
            
            # Validate on-page SEO analysis
            self._validate_onpage_seo(response.get("onpage_seo_analysis", {}), validation_result)
            
            # Validate recommendations
            self._validate_recommendations(response.get("recommendations", []), validation_result)
            
            # Validate overall score
            self._validate_overall_score(response.get("overall_score"), validation_result)
            
            # Calculate quality score
            validation_result["quality_score"] = self._calculate_quality_score(validation_result)
            
            # Determine if response is valid
            validation_result["is_valid"] = (
                len(validation_result["errors"]) == 0 and
                len(validation_result["missing_fields"]) == 0 and
                validation_result["quality_score"] >= 70
            )
            
        except Exception as e:
            validation_result["is_valid"] = False
            validation_result["errors"].append(f"Validation error: {str(e)}")
        
        return validation_result
    
    def _validate_basic_structure(self, response: Dict[str, Any], validation_result: Dict[str, Any]) -> None:
        """Validate basic response structure"""
        if not isinstance(response, dict):
            validation_result["errors"].append("Response must be a dictionary")
            return
        
        # Check required fields
        for field in self.required_fields:
            if field not in response:
                validation_result["missing_fields"].append(field)
            elif response[field] is None:
                validation_result["missing_fields"].append(f"{field} (null value)")
    
    def _validate_technical_seo(self, technical_seo: Dict[str, Any], validation_result: Dict[str, Any]) -> None:
        """Validate technical SEO analysis"""
        if not isinstance(technical_seo, dict):
            validation_result["errors"].append("Technical SEO analysis must be a dictionary")
            return
        
        rules = self.validation_rules["technical_seo_analysis"]
        
        for subfield in rules["required_subfields"]:
            if subfield not in technical_seo:
                validation_result["missing_fields"].append(f"technical_seo_analysis.{subfield}")
            elif not isinstance(technical_seo[subfield], dict):
                validation_result["errors"].append(f"technical_seo_analysis.{subfield} must be a dictionary")
        
        # Validate scores if present
        for key, value in technical_seo.items():
            if isinstance(value, dict) and "score" in value:
                score = value["score"]
                if not isinstance(score, (int, float)) or not (0 <= score <= 100):
                    validation_result["invalid_data"].append(f"technical_seo_analysis.{key}.score must be between 0-100")
    
    def _validate_onpage_seo(self, onpage_seo: Dict[str, Any], validation_result: Dict[str, Any]) -> None:
        """Validate on-page SEO analysis"""
        if not isinstance(onpage_seo, dict):
            validation_result["errors"].append("On-page SEO analysis must be a dictionary")
            return
        
        rules = self.validation_rules["onpage_seo_analysis"]
        
        for subfield in rules["required_subfields"]:
            if subfield not in onpage_seo:
                validation_result["missing_fields"].append(f"onpage_seo_analysis.{subfield}")
            elif not isinstance(onpage_seo[subfield], dict):
                validation_result["errors"].append(f"onpage_seo_analysis.{subfield} must be a dictionary")
        
        # Validate scores if present
        for key, value in onpage_seo.items():
            if isinstance(value, dict) and "score" in value:
                score = value["score"]
                if not isinstance(score, (int, float)) or not (0 <= score <= 100):
                    validation_result["invalid_data"].append(f"onpage_seo_analysis.{key}.score must be between 0-100")
    
    def _validate_recommendations(self, recommendations: List[str], validation_result: Dict[str, Any]) -> None:
        """Validate recommendations"""
        if not isinstance(recommendations, list):
            validation_result["errors"].append("Recommendations must be a list")
            return
        
        if len(recommendations) == 0:
            validation_result["warnings"].append("No recommendations provided")
        elif len(recommendations) > 20:
            validation_result["warnings"].append("Too many recommendations (should be <= 20)")
        
        for i, rec in enumerate(recommendations):
            if not isinstance(rec, str):
                validation_result["invalid_data"].append(f"Recommendation {i} must be a string")
            elif len(rec.strip()) == 0:
                validation_result["invalid_data"].append(f"Recommendation {i} is empty")
            elif len(rec) > 500:
                validation_result["warnings"].append(f"Recommendation {i} is too long (> 500 chars)")
    
    def _validate_overall_score(self, overall_score: Any, validation_result: Dict[str, Any]) -> None:
        """Validate overall score"""
        if overall_score is None:
            validation_result["missing_fields"].append("overall_score")
            return
        
        if not isinstance(overall_score, (int, float)):
            validation_result["errors"].append("Overall score must be a number")
            return
        
        if not (0 <= overall_score <= 100):
            validation_result["errors"].append("Overall score must be between 0-100")
            return
        
        # Check if score is consistent with analysis
        if overall_score > 90:
            validation_result["warnings"].append("Very high score (>90) - verify if accurate")
        elif overall_score < 30:
            validation_result["warnings"].append("Very low score (<30) - may indicate serious issues")
    
    def _calculate_quality_score(self, validation_result: Dict[str, Any]) -> int:
        """Calculate overall quality score for the response"""
        base_score = 100
        
        # Deduct points for errors
        base_score -= len(validation_result["errors"]) * 20
        
        # Deduct points for missing fields
        base_score -= len(validation_result["missing_fields"]) * 15
        
        # Deduct points for invalid data
        base_score -= len(validation_result["invalid_data"]) * 10
        
        # Deduct points for warnings
        base_score -= len(validation_result["warnings"]) * 5
        
        return max(0, min(100, base_score))
    
    def get_validation_summary(self, validation_result: Dict[str, Any]) -> str:
        """Get human-readable validation summary"""
        if validation_result["is_valid"]:
            return f"✅ Valid response (Quality Score: {validation_result['quality_score']}/100)"
        
        issues = []
        if validation_result["errors"]:
            issues.append(f"Errors: {len(validation_result['errors'])}")
        if validation_result["missing_fields"]:
            issues.append(f"Missing fields: {len(validation_result['missing_fields'])}")
        if validation_result["invalid_data"]:
            issues.append(f"Invalid data: {len(validation_result['invalid_data'])}")
        
        return f"❌ Invalid response ({', '.join(issues)}) - Quality Score: {validation_result['quality_score']}/100"
