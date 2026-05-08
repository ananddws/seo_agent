# SEO Agent

A comprehensive SEO analysis tool that uses AI Studio for intelligent website analysis. The agent analyzes URLs for both technical and on-page SEO optimization. 

## Features

### Core Components
- **Tool Registry**: Central management system for SEO analysis tools
- **Planner**: Task planning and execution management
- **Validator**: Validates AI Studio responses for quality and accuracy
- **Planner Agent**: Master coordinator with Excel output integration

### Input Support
- **URL Analysis**: Analyze live websites with automatic site crawlings, SSL, sitemaps, robots.txt
- **On-Page SEO**: Title tags, meta descriptions, headers, keywords, internal links

### SEO Analysis Types
- **Technical SEO**: Page speed, mobile responsiveness, SSL, sitemaps, robots.txt
- **On-Page SEO**: Title tags, meta descriptions, headers, keywords, internal links

### AI-Powered Analysis
- Uses Google AI Studio (Gemini Pro) for intelligent SEO analysis
- No hardcoded rules - dynamic analysis based on AI understanding
- Comprehensive recommendations and insights

## Installation

1. Clone or download the SEO Agent
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up AI Studio API key:
```bash
cp .env.example .env
# Edit .env and add your AI Studio API key
```

## Usage

### Command Line Interface

#### Basic URL Analysis
```bash
python main.py --url https://example.com
```

#### Analysis with Target Keywords
```bash
python main.py --url https://example.com --keywords "seo,optimization,marketing"
```

#### Technical SEO Only
```bash
python main.py --url https://example.com --technical-only
```

#### On-Page SEO Only
```bash
python main.py --url https://example.com --onpage-only
```

#### Custom Output File
```bash
python main.py --url https://example.com --output my_seo_report.xlsx
```

#### List Available Tools
```bash
python main.py --list-tools
```

#### Verbose Output
```bash
python main.py --url https://example.com --verbose
```

## Configuration

### Environment Variables
- `AI_STUDIO_API_KEY`: Your Google AI Studio API key (required)
- `AI_STUDIO_MODEL`: AI Studio model to use (default: gemini-pro)
- `EXCEL_FILENAME`: Output Excel filename (default: seo_analysis_report.xlsx)

### Analysis Options
- **Full Analysis**: Both technical and on-page SEO
- **Technical Only**: Page speed, mobile, SSL, sitemap, robots.txt
- **On-Page Only**: Title, meta description, headers, keywords, links

## Output

### Excel Report
The agent generates a comprehensive Excel report with:
- **Task Plan Sheet**: Shows all tasks, their status, and execution details
- **Summary Sheet**: Overall analysis statistics and results
- **Detailed Analysis**: Full SEO analysis with AI-powered insights

### Analysis Results
Each analysis includes:
- **Score**: 0-100 rating for each SEO aspect
- **Issues**: Identified problems and priorities
- **Recommendations**: Actionable improvement suggestions
- **AI Insights**: Detailed analysis from AI Studio

## Architecture

```
seo_agent/
├── main.py                 # Main entry point
├── requirements.txt        # Dependencies
├── config.py              # Configuration
├── .env.example           # Environment variables template
├── agents/                # Agent components
│   ├── planner_agent.py   # Master planner with Excel integration
│   ├── seo_agent.py       # Main SEO orchestrator
│   └── validator.py       # Response validation
├── tools/                 # SEO analysis tools
│   ├── registry.py        # Tool registry
│   ├── planner.py         # Task planning
│   ├── technical_seo.py   # Technical SEO tools
│   └── onpage_seo.py     # On-page SEO tools
├── handlers/              # Input processing
│   └── input_handler.py   # URL handling with site crawling
└── utils/                 # Utilities
    └── ai_studio_client.py # AI Studio API client
```

## Error Handling

The agent includes comprehensive error handling:
- Network errors and timeouts
- Invalid URLs
- API rate limiting and failures
- Malformed HTML and XML

## Security

- Secure API key management through environment variables
- Input validation and sanitization
- Safe file handling with size limits
- Error messages without sensitive information

## Examples

### Analyze a Website
```bash
python main.py --url https://example.com --verbose
```

Output:
```
✅ SEO Analysis Completed Successfully!
📊 Results saved to: seo_analysis_report.xlsx

📈 Analysis Summary:
============================================================
   Total tasks: 5
   Completed: 5
   Failed: 0
   Technical SEO Score: 85.0/100
   On-Page SEO Score: 78.5/100
```

## Contributing

The agent is designed to be modular and extensible. You can:
- Add new SEO tools to the registry
- Extend AI Studio prompts for better analysis
- Enhance validation rules

## License

This project is provided as-is for educational and commercial use.
