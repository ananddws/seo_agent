#!/usr/bin/env python3
"""
SEO Agent - Main Entry Point

This is the main entry point for the SEO Agent application.
It provides a command-line interface for analyzing URLs.
"""

import argparse
import sys
import os
from typing import List, Dict, Any

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.seo_agent import SEOAgent
from config import Config

def main():
    """Main function to run the SEO Agent"""
    parser = argparse.ArgumentParser(
        description="SEO Agent - Analyze websites for SEO optimization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --url https://example.com
  python main.py --url https://example.com --keywords "seo,optimization,marketing"
  python main.py --url https://example.com --technical-only
  python main.py --url https://example.com --onpage-only
        """
    )
    
    # Input source argument (URL only)
    parser.add_argument(
        '--url', 
        type=str,
        required=False,
        help='URL to analyze'
    )
    
    # Analysis type arguments (mutually exclusive)
    analysis_group = parser.add_mutually_exclusive_group()
    analysis_group.add_argument(
        '--technical-only',
        action='store_true',
        help='Perform technical SEO analysis only'
    )
    analysis_group.add_argument(
        '--onpage-only',
        action='store_true',
        help='Perform on-page SEO analysis only'
    )
    
    # Optional arguments
    parser.add_argument(
        '--keywords',
        type=str,
        help='Comma-separated list of target keywords'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=Config.EXCEL_FILENAME,
        help=f'Output Excel file name (default: {Config.EXCEL_FILENAME})'
    )
    parser.add_argument(
        '--list-tools',
        action='store_true',
        help='List all available SEO tools'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.list_tools and not args.url:
        parser.error("--url is required unless using --list-tools")
    
    try:
        # Validate configuration
        Config.validate_config()
        
        # Initialize SEO Agent
        if args.verbose:
            print("Initializing SEO Agent...")
        
        seo_agent = SEOAgent()
        
        # List tools if requested
        if args.list_tools:
            tools_info = seo_agent.get_available_tools()
            print("\nAvailable SEO Tools:")
            print("=" * 50)
            print(f"Total tools: {tools_info['total_tools']}")
            
            for tool_name, tool_info in tools_info["tools"].items():
                print(f"  - {tool_name}: {tool_info['description']}")
            
            return
        
        # Parse keywords
        target_keywords = None
        if args.keywords:
            target_keywords = [kw.strip() for kw in args.keywords.split(',')]
            if args.verbose:
                print(f"Target keywords: {target_keywords}")
        
        # Update Excel filename if provided
        if args.output != Config.EXCEL_FILENAME:
            Config.EXCEL_FILENAME = args.output
            if args.verbose:
                print(f"Output file: {args.output}")
        
        # Determine analysis type
        analysis_type = "full"
        if args.technical_only:
            analysis_type = "technical"
        elif args.onpage_only:
            analysis_type = "onpage"
        
        # Perform analysis
        if args.url:
            if args.verbose:
                print(f"Analyzing URL: {args.url}")
            
            if analysis_type == "technical":
                results = seo_agent.technical_seo_only("url", args.url)
            elif analysis_type == "onpage":
                results = seo_agent.onpage_seo_only("url", args.url, target_keywords)
            else:
                results = seo_agent.analyze_single_url(args.url, target_keywords)
        
        # Display results
        if args.verbose:
            print("\nAnalysis completed!")
        
        if results.get("success", False):
            print(f"\n✅ SEO Analysis Completed Successfully!")
            print(f"📊 Results saved to: {results.get('excel_file', 'Unknown')}")
            
            # Display detailed findings
            print(f"\n🔍 DETAILED SEO FINDINGS:")
            print("=" * 60)
            
            # Get detailed analysis results
            analysis_results = results.get("results", {})
            
            # Check if this is a site-wide analysis
            input_data = analysis_results.get("input_processing", {})
            if input_data.get("site_analysis", False):
                print(f"\n🌐 SITE-WIDE ANALYSIS SUMMARY:")
                print("=" * 60)
                
                site_summary = input_data.get("site_summary", {})
                print(f"📊 Total Pages Analyzed: {site_summary.get('total_pages_analyzed', 0)}")
                print(f"📝 Total Words: {site_summary.get('total_words', 0):,}")
                print(f"📏 Average Content Length: {site_summary.get('average_content_length', 0):,} characters")
                print(f"📄 Pages with Meta Description: {site_summary.get('pages_with_meta_description', 0)} ({site_summary.get('meta_description_coverage', 0):.1f}%)")
                print(f"📱 Pages with Viewport: {site_summary.get('pages_with_viewport', 0)} ({site_summary.get('viewport_coverage', 0):.1f}%)")
                print(f"🖼️ Total Missing Alt Tags: {site_summary.get('total_missing_alt_tags', 0)}")
                print(f"⚠️ Total Issues Found: {site_summary.get('total_issues_found', 0)}")
                
                # Show critical issues
                critical_issues = site_summary.get("critical_issues", [])
                if critical_issues:
                    print(f"\n🚨 CRITICAL ISSUES (Top {len(critical_issues)}):")
                    for i, issue in enumerate(critical_issues, 1):
                        print(f"   {i}. {issue}")
                
                # Show individual page details
                pages = input_data.get("pages", [])
                if pages:
                    print(f"\n📄 INDIVIDUAL PAGE ANALYSIS:")
                    print("=" * 60)
                    for i, page in enumerate(pages, 1):
                        print(f"\n🔍 Page {i}: {page['url']}")
                        print(f"   📝 Title: {page.get('title', 'No title')[:50]}{'...' if len(page.get('title', '')) > 50 else ''}")
                        print(f"   📄 Meta Description: {'✅ Present' if page.get('meta_description') else '❌ Missing'}")
                        print(f"   📱 Viewport: {'✅ Present' if page.get('viewport') else '❌ Missing'}")
                        print(f"   🖼️ Images: {len(page.get('images', []))} total, {len(page.get('missing_alt_tags', []))} missing alt tags")
                        print(f"   📊 Word Count: {page.get('word_count', 0)}")
                        
                        # Show page-specific issues
                        page_issues = []
                        if not page.get('meta_description'):
                            page_issues.append("Missing meta description")
                        if not page.get('viewport'):
                            page_issues.append("Missing viewport")
                        if page.get('missing_alt_tags'):
                            page_issues.append(f"{len(page['missing_alt_tags'])} images missing alt tags")
                        
                        if page_issues:
                            print(f"   ⚠️ Issues: {', '.join(page_issues)}")
                        else:
                            print(f"   ✅ No critical issues found")
            
            # Technical SEO specific findings
            if "technical_seo_analysis" in analysis_results:
                tech_analysis = analysis_results["technical_seo_analysis"]
                print(f"\n🔧 TECHNICAL SEO ISSUES:")
                
                # Display specific findings from AI analysis
                if "specific_findings" in tech_analysis:
                    for finding in tech_analysis["specific_findings"]:
                        print(f"   • {finding}")
                
                # Display missing alt tags
                tech_details = tech_analysis.get("ai_analysis", {}).get("technical_seo_analysis", {})
                if "missing_alt_tags" in tech_details:
                    print(f"\n   🖼️ MISSING ALT TAGS:")
                    for alt_issue in tech_details["missing_alt_tags"]:
                        print(f"   • {alt_issue}")
                
                # Display broken links
                if "broken_links" in tech_details:
                    print(f"\n   🔗 BROKEN LINKS:")
                    for broken in tech_details["broken_links"]:
                        print(f"   • {broken}")
                
                # Display robots.txt status
                if "robots_txt" in tech_details:
                    robots_info = tech_details["robots_txt"]
                    status = "Found" if robots_info.get("found") else "Not Found"
                    print(f"\n   🤖 ROBOTS.TXT: {status}")
                    if robots_info.get("specific_issues"):
                        for issue in robots_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # Display sitemap status
                if "sitemap_status" in tech_details:
                    sitemap_info = tech_details["sitemap_status"]
                    status = "Found" if sitemap_info.get("found") else "Not Found"
                    print(f"\n   🗺️ SITEMAP.XML: {status}")
                    if sitemap_info.get("specific_issues"):
                        for issue in sitemap_info["specific_issues"]:
                            print(f"   • {issue}")
            
            # On-Page SEO specific findings
            if "onpage_seo_analysis" in analysis_results:
                onpage_analysis = analysis_results["onpage_seo_analysis"]
                print(f"\n📝 ON-PAGE SEO ISSUES:")
                
                # Display specific findings from AI analysis
                if "specific_findings" in onpage_analysis:
                    for finding in onpage_analysis["specific_findings"]:
                        print(f"   • {finding}")
                
                # Get AI analysis data
                ai_data = onpage_analysis.get("ai_analysis", {})
                onpage_details = ai_data.get("onpage_seo_analysis", {})
                
                # Display H1 tag issues
                if "header_tags" in onpage_details:
                    header_info = onpage_details["header_tags"]
                    if "specific_issues" in header_info:
                        print(f"\n   📄 HEADER TAG ISSUES:")
                        for issue in header_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # Display title tag issues
                if "title_tag" in onpage_details:
                    title_info = onpage_details["title_tag"]
                    if "specific_issues" in title_info:
                        print(f"\n   🏷️ TITLE TAG ISSUES:")
                        for issue in title_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # Display meta description issues
                if "meta_description" in onpage_details:
                    meta_info = onpage_details["meta_description"]
                    if "specific_issues" in meta_info:
                        print(f"\n   📋 META DESCRIPTION ISSUES:")
                        for issue in meta_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # Display keyword issues
                if "keyword_analysis" in onpage_details:
                    keyword_info = onpage_details["keyword_analysis"]
                    if "specific_issues" in keyword_info:
                        print(f"\n   🔍 KEYWORD ISSUES:")
                        for issue in keyword_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # Display internal link issues
                if "internal_links" in onpage_details:
                    link_info = onpage_details["internal_links"]
                    if "specific_issues" in link_info:
                        print(f"\n   🔗 INTERNAL LINK ISSUES:")
                        for issue in link_info["specific_issues"]:
                            print(f"   • {issue}")
                
                # If no specific issues found, show overall findings
                if not any([
                    "specific_findings" in onpage_analysis,
                    "header_tags" in onpage_details and "specific_issues" in onpage_details.get("header_tags", {}),
                    "title_tag" in onpage_details and "specific_issues" in onpage_details.get("title_tag", {}),
                    "meta_description" in onpage_details and "specific_issues" in onpage_details.get("meta_description", {})
                ]):
                    print("   • No specific on-page SEO issues identified")
                    if onpage_analysis.get("overall_score"):
                        print(f"   • Overall on-page SEO score: {onpage_analysis['overall_score']}/100")
            
            # Display summary
            summary = seo_agent.get_analysis_summary(results)
            print(f"\n📈 ANALYSIS SUMMARY:")
            print("=" * 60)
            print(f"   Total tasks: {summary.get('total_tasks', 0)}")
            print(f"   Completed: {summary.get('completed_tasks', 0)}")
            print(f"   Failed: {summary.get('failed_tasks', 0)}")
            
            # Display technical SEO score
            if 'technical_seo_validation' in summary:
                print(f"   Technical SEO Score: {summary['technical_seo_validation']:.1f}/100")
            elif 'technical_seo_avg_score' in summary:
                print(f"   Technical SEO Score: {summary['technical_seo_avg_score']:.1f}/100")
            
            # Display on-page SEO score
            if 'onpage_seo_validation' in summary:
                print(f"   On-Page SEO Score: {summary['onpage_seo_validation']:.1f}/100")
            elif 'onpage_seo_avg_score' in summary:
                print(f"   On-Page SEO Score: {summary['onpage_seo_avg_score']:.1f}/100")
            
            if args.verbose:
                print(f"\n🔧 TASK EXECUTION DETAILS:")
                task_summary = results.get("task_summary", {})
                for task_id, task_info in task_summary.get("tasks", {}).items():
                    status = task_info["status"]
                    name = task_info["name"]
                    print(f"   {status:12} - {name}")
                    if task_info.get("error"):
                        print(f"               Error: {task_info['error']}")
        
        else:
            print(f"\n❌ SEO Analysis Failed!")
            error = results.get("error", "Unknown error")
            print(f"Error: {error}")
            
            if args.verbose:
                print(f"\n🔧 Task Summary:")
                task_summary = results.get("task_summary", {})
                for task_id, task_info in task_summary.get("tasks", {}).items():
                    status = task_info["status"]
                    name = task_info["name"]
                    print(f"   {status:12} - {name}")
                    if task_info.get("error"):
                        print(f"               Error: {task_info['error']}")
            
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        if args.verbose if 'args' in locals() else False:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
