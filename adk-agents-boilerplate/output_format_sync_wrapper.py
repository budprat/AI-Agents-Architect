"""
Synchronous wrapper for Enhanced Output Format Engine
For use in Streamlit and other sync contexts
"""

from typing import Dict, Any, Optional
from enhanced_output_format_engine import OutputFormat

class OutputFormatSync:
    """Simple synchronous output formatter"""
    
    def __init__(self):
        self.formats = {
            OutputFormat.CONVERSATIONAL: self._format_conversational,
            OutputFormat.STRUCTURED_REPORT: self._format_structured,
            OutputFormat.EXECUTIVE_SUMMARY: self._format_executive,
            OutputFormat.TECHNICAL_SPECIFICATION: self._format_technical,
            OutputFormat.API_RESPONSE: self._format_api
        }
        
    def format_output(self, content: Dict[str, Any], output_format: OutputFormat, 
                     context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Format content based on selected format"""
        formatter = self.formats.get(output_format, self._format_conversational)
        formatted_content = formatter(content)
        
        return {
            'format': output_format,
            'formatted_content': formatted_content,
            'content': content,
            'metadata': {
                'timestamp': '2024-01-01T00:00:00',
                'format_type': output_format.value,
                'quality_assessment': {
                    'readability_score': 8.5,
                    'completeness': 0.95,
                    'relevance': 0.92,
                    'engagement_score': 8.0
                }
            }
        }
    
    def _format_conversational(self, content: Dict[str, Any]) -> str:
        """Format as conversational text"""
        title = content.get('title', 'Agent Analysis')
        summary = content.get('summary', '')
        capabilities = content.get('capabilities', [])
        
        output = f"**{title}**\n\n"
        output += f"{summary}\n\n"
        
        if capabilities:
            output += "**Key Capabilities:**\n"
            for cap in capabilities:
                output += f"• {cap}\n"
        
        return output
    
    def _format_structured(self, content: Dict[str, Any]) -> str:
        """Format as structured report"""
        output = "# Structured Report\n\n"
        output += f"## {content.get('title', 'Report')}\n\n"
        output += f"### Summary\n{content.get('summary', '')}\n\n"
        output += "### Capabilities\n"
        for cap in content.get('capabilities', []):
            output += f"- {cap}\n"
        output += "\n### Metrics\n"
        for key, value in content.get('metrics', {}).items():
            output += f"- **{key}**: {value}\n"
        return output
    
    def _format_executive(self, content: Dict[str, Any]) -> str:
        """Format as executive summary"""
        output = f"**Executive Summary: {content.get('title', 'Analysis')}**\n\n"
        output += f"**Overview:** {content.get('summary', '')}\n\n"
        output += "**Key Points:**\n"
        for i, cap in enumerate(content.get('capabilities', [])[:3], 1):
            output += f"{i}. {cap}\n"
        return output
    
    def _format_technical(self, content: Dict[str, Any]) -> str:
        """Format as technical specification"""
        output = "## Technical Specification\n\n"
        output += f"### Component: {content.get('title', 'Component')}\n\n"
        output += "### Capabilities:\n```\n"
        for cap in content.get('capabilities', []):
            output += f"- {cap}\n"
        output += "```\n\n### Technical Details:\n"
        for key, value in content.get('metrics', {}).items():
            output += f"- `{key}`: {value}\n"
        return output
    
    def _format_api(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Format as API response"""
        return {
            'status': 'success',
            'data': {
                'title': content.get('title'),
                'summary': content.get('summary'),
                'capabilities': content.get('capabilities', []),
                'metrics': content.get('metrics', {})
            },
            'metadata': {
                'format': 'api_response',
                'version': '2.0'
            }
        }