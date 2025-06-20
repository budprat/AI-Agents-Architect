"""Asset Generation Module.

Generates various types of assets:
- Interactive charts (using Plotly)
- Dashboards (HTML/CSS)
- Jupyter notebooks
- Research reports
"""

import json
import logging
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import base64
from io import BytesIO
import os

# Optional imports with fallbacks
try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Plotly not available. Chart generation will be limited.")

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import nbformat
    from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
    NBFORMAT_AVAILABLE = True
except ImportError:
    NBFORMAT_AVAILABLE = False

logger = logging.getLogger(__name__)


class AssetGenerator:
    """Generates various types of visualization and documentation assets."""
    
    def __init__(self, output_dir: str = "./generated_assets"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    async def generate_chart(self, data: Dict[str, Any], chart_type: str = "bar",
                           title: str = "Chart", **kwargs) -> Dict[str, Any]:
        """
        Generate interactive chart.
        
        Args:
            data: Chart data
            chart_type: Type of chart (bar, line, scatter, pie, network, etc.)
            title: Chart title
            **kwargs: Additional chart parameters
            
        Returns:
            Dictionary with chart info and file path
        """
        if not PLOTLY_AVAILABLE:
            return self._generate_fallback_chart(data, chart_type, title)
        
        try:
            if chart_type == "bar":
                fig = self._create_bar_chart(data, title, **kwargs)
            elif chart_type == "line":
                fig = self._create_line_chart(data, title, **kwargs)
            elif chart_type == "scatter":
                fig = self._create_scatter_chart(data, title, **kwargs)
            elif chart_type == "pie":
                fig = self._create_pie_chart(data, title, **kwargs)
            elif chart_type == "network":
                fig = self._create_network_chart(data, title, **kwargs)
            elif chart_type == "heatmap":
                fig = self._create_heatmap(data, title, **kwargs)
            elif chart_type == "sankey":
                fig = self._create_sankey_diagram(data, title, **kwargs)
            else:
                fig = self._create_bar_chart(data, title, **kwargs)
            
            # Save chart
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{chart_type}_{timestamp}.html"
            filepath = os.path.join(self.output_dir, filename)
            
            fig.write_html(filepath)
            
            # Also save as image if possible
            image_path = None
            try:
                image_filename = f"{chart_type}_{timestamp}.png"
                image_path = os.path.join(self.output_dir, image_filename)
                fig.write_image(image_path)
            except:
                pass  # Image export might fail without kaleido
            
            return {
                "type": "chart",
                "chart_type": chart_type,
                "title": title,
                "file_path": filepath,
                "image_path": image_path,
                "interactive": True,
                "timestamp": timestamp
            }
            
        except Exception as e:
            logger.error(f"Error generating chart: {e}")
            return self._generate_fallback_chart(data, chart_type, title)
    
    def _create_bar_chart(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create bar chart."""
        x_data = data.get('x', data.get('categories', []))
        y_data = data.get('y', data.get('values', []))
        
        fig = go.Figure(data=[
            go.Bar(x=x_data, y=y_data, name=data.get('name', 'Values'))
        ])
        
        fig.update_layout(
            title=title,
            xaxis_title=kwargs.get('x_label', 'Category'),
            yaxis_title=kwargs.get('y_label', 'Value'),
            template='plotly_white'
        )
        
        return fig
    
    def _create_line_chart(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create line chart."""
        fig = go.Figure()
        
        # Handle multiple lines
        if 'lines' in data:
            for line in data['lines']:
                fig.add_trace(go.Scatter(
                    x=line.get('x', []),
                    y=line.get('y', []),
                    mode='lines+markers',
                    name=line.get('name', 'Line')
                ))
        else:
            x_data = data.get('x', [])
            y_data = data.get('y', [])
            fig.add_trace(go.Scatter(x=x_data, y=y_data, mode='lines+markers'))
        
        fig.update_layout(
            title=title,
            xaxis_title=kwargs.get('x_label', 'X'),
            yaxis_title=kwargs.get('y_label', 'Y'),
            template='plotly_white'
        )
        
        return fig
    
    def _create_scatter_chart(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create scatter plot."""
        x_data = data.get('x', [])
        y_data = data.get('y', [])
        
        fig = go.Figure(data=[
            go.Scatter(
                x=x_data,
                y=y_data,
                mode='markers',
                marker=dict(
                    size=data.get('size', 10),
                    color=data.get('color', 'blue')
                )
            )
        ])
        
        fig.update_layout(
            title=title,
            xaxis_title=kwargs.get('x_label', 'X'),
            yaxis_title=kwargs.get('y_label', 'Y'),
            template='plotly_white'
        )
        
        return fig
    
    def _create_pie_chart(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create pie chart."""
        labels = data.get('labels', [])
        values = data.get('values', [])
        
        fig = go.Figure(data=[
            go.Pie(labels=labels, values=values)
        ])
        
        fig.update_layout(title=title)
        
        return fig
    
    def _create_network_chart(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create network graph."""
        nodes = data.get('nodes', [])
        edges = data.get('edges', [])
        
        # Create node positions (simple circular layout)
        import math
        n_nodes = len(nodes)
        node_x = []
        node_y = []
        
        for i in range(n_nodes):
            angle = 2 * math.pi * i / n_nodes
            node_x.append(math.cos(angle))
            node_y.append(math.sin(angle))
        
        # Create edges
        edge_x = []
        edge_y = []
        
        for edge in edges:
            if 'source' in edge and 'target' in edge:
                try:
                    source_idx = next(i for i, n in enumerate(nodes) if n.get('id') == edge['source'])
                    target_idx = next(i for i, n in enumerate(nodes) if n.get('id') == edge['target'])
                    edge_x.extend([node_x[source_idx], node_x[target_idx], None])
                    edge_y.extend([node_y[source_idx], node_y[target_idx], None])
                except:
                    pass
        
        # Create figure
        fig = go.Figure()
        
        # Add edges
        fig.add_trace(go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines',
            showlegend=False
        ))
        
        # Add nodes
        fig.add_trace(go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[n.get('label', n.get('id', '')) for n in nodes],
            textposition="top center",
            marker=dict(
                size=20,
                color='lightblue',
                line=dict(color='darkblue', width=2)
            )
        ))
        
        fig.update_layout(
            title=title,
            showlegend=False,
            template='plotly_white',
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        
        return fig
    
    def _create_heatmap(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create heatmap."""
        z_data = data.get('z', data.get('values', [[]]))
        x_labels = data.get('x', [])
        y_labels = data.get('y', [])
        
        fig = go.Figure(data=go.Heatmap(
            z=z_data,
            x=x_labels,
            y=y_labels,
            colorscale='Viridis'
        ))
        
        fig.update_layout(title=title)
        
        return fig
    
    def _create_sankey_diagram(self, data: Dict[str, Any], title: str, **kwargs) -> go.Figure:
        """Create Sankey diagram."""
        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="black", width=0.5),
                label=data.get('labels', [])
            ),
            link=dict(
                source=data.get('source', []),
                target=data.get('target', []),
                value=data.get('value', [])
            )
        )])
        
        fig.update_layout(title=title)
        
        return fig
    
    def _generate_fallback_chart(self, data: Dict[str, Any], chart_type: str, 
                               title: str) -> Dict[str, Any]:
        """Generate simple ASCII chart as fallback."""
        ascii_chart = f"""
{title}
{'=' * len(title)}

Chart Type: {chart_type}
Data Points: {len(data.get('x', data.get('values', [])))}

[ASCII chart visualization not available - install plotly for interactive charts]
"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{chart_type}_{timestamp}.txt"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(ascii_chart)
        
        return {
            "type": "chart",
            "chart_type": chart_type,
            "title": title,
            "file_path": filepath,
            "interactive": False,
            "timestamp": timestamp
        }
    
    async def create_dashboard(self, data: Dict[str, Any], title: str = "Dashboard") -> Dict[str, Any]:
        """
        Create HTML dashboard with multiple visualizations.
        
        Args:
            data: Dashboard data including metrics, charts, etc.
            title: Dashboard title
            
        Returns:
            Dictionary with dashboard info and file path
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create dashboard HTML
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .dashboard {{
            max-width: 1400px;
            margin: 0 auto;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .metric-card {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            text-align: center;
            transition: transform 0.2s;
        }}
        .metric-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }}
        .metric-value {{
            font-size: 36px;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        .metric-label {{
            color: #666;
            font-size: 14px;
            text-transform: uppercase;
        }}
        .section {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        .section-title {{
            font-size: 24px;
            margin-bottom: 20px;
            color: #333;
        }}
        .chart-container {{
            margin: 20px 0;
            padding: 20px;
            background: #f9f9f9;
            border-radius: 8px;
        }}
        .timestamp {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 40px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e0e0e0;
        }}
        th {{
            background-color: #f8f8f8;
            font-weight: 600;
            color: #333;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="header">
            <h1>{title}</h1>
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        </div>
"""
        
        # Add metrics section
        if 'metrics' in data:
            html_content += '<div class="metrics">\n'
            for metric_name, metric_value in data['metrics'].items():
                formatted_name = metric_name.replace('_', ' ').title()
                if isinstance(metric_value, (int, float)):
                    if metric_value > 1000:
                        formatted_value = f"{metric_value:,.0f}"
                    else:
                        formatted_value = f"{metric_value:.2f}"
                else:
                    formatted_value = str(metric_value)
                
                html_content += f"""
            <div class="metric-card">
                <div class="metric-label">{formatted_name}</div>
                <div class="metric-value">{formatted_value}</div>
            </div>
"""
            html_content += '</div>\n'
        
        # Add data tables
        if 'tables' in data:
            for table_name, table_data in data['tables'].items():
                html_content += f"""
        <div class="section">
            <h2 class="section-title">{table_name}</h2>
            <table>
"""
                # Add headers
                if table_data and len(table_data) > 0:
                    headers = table_data[0].keys() if isinstance(table_data[0], dict) else []
                    if headers:
                        html_content += "<tr>"
                        for header in headers:
                            html_content += f"<th>{header}</th>"
                        html_content += "</tr>\n"
                    
                    # Add rows
                    for row in table_data:
                        html_content += "<tr>"
                        for header in headers:
                            value = row.get(header, '')
                            html_content += f"<td>{value}</td>"
                        html_content += "</tr>\n"
                
                html_content += """
            </table>
        </div>
"""
        
        # Add charts placeholder
        if 'charts' in data:
            html_content += """
        <div class="section">
            <h2 class="section-title">Visualizations</h2>
"""
            for chart_info in data['charts']:
                html_content += f"""
            <div class="chart-container">
                <h3>{chart_info.get('title', 'Chart')}</h3>
                <p>Chart type: {chart_info.get('type', 'Unknown')}</p>
                <p><a href="{chart_info.get('file_path', '#')}">View Interactive Chart</a></p>
            </div>
"""
            html_content += "</div>\n"
        
        # Add summary section
        if 'summary' in data:
            html_content += f"""
        <div class="section">
            <h2 class="section-title">Summary</h2>
            <p>{data['summary']}</p>
        </div>
"""
        
        # Close HTML
        html_content += f"""
        <div class="timestamp">
            Dashboard generated at {datetime.now().isoformat()}
        </div>
    </div>
</body>
</html>
"""
        
        # Save dashboard
        filename = f"dashboard_{timestamp}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return {
            "type": "dashboard",
            "title": title,
            "file_path": filepath,
            "metrics_count": len(data.get('metrics', {})),
            "tables_count": len(data.get('tables', {})),
            "charts_count": len(data.get('charts', [])),
            "timestamp": timestamp
        }
    
    async def create_notebook(self, cells: List[Dict[str, Any]], 
                            title: str = "Research Notebook") -> Dict[str, Any]:
        """
        Create Jupyter notebook.
        
        Args:
            cells: List of cell definitions
            title: Notebook title
            
        Returns:
            Dictionary with notebook info and file path
        """
        if not NBFORMAT_AVAILABLE:
            return self._create_fallback_notebook(cells, title)
        
        # Create notebook
        nb = new_notebook()
        
        # Add title cell
        nb.cells.append(new_markdown_cell(f"# {title}\n\nGenerated on {datetime.now().strftime('%B %d, %Y')}"))
        
        # Add cells
        for cell_def in cells:
            cell_type = cell_def.get('type', 'markdown')
            content = cell_def.get('content', '')
            
            if cell_type == 'markdown':
                nb.cells.append(new_markdown_cell(content))
            elif cell_type == 'code':
                nb.cells.append(new_code_cell(content))
        
        # Save notebook
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"notebook_{timestamp}.ipynb"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            nbformat.write(nb, f)
        
        return {
            "type": "notebook",
            "title": title,
            "file_path": filepath,
            "cell_count": len(nb.cells),
            "timestamp": timestamp
        }
    
    def _create_fallback_notebook(self, cells: List[Dict[str, Any]], 
                                 title: str) -> Dict[str, Any]:
        """Create simple markdown file as notebook fallback."""
        content = f"# {title}\n\nGenerated on {datetime.now().strftime('%B %d, %Y')}\n\n"
        
        for i, cell in enumerate(cells):
            cell_type = cell.get('type', 'markdown')
            cell_content = cell.get('content', '')
            
            if cell_type == 'code':
                content += f"\n```python\n{cell_content}\n```\n"
            else:
                content += f"\n{cell_content}\n"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"notebook_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "type": "notebook",
            "title": title,
            "file_path": filepath,
            "cell_count": len(cells),
            "timestamp": timestamp,
            "format": "markdown"
        }
    
    async def create_report(self, content: Dict[str, Any], 
                          format: str = "html") -> Dict[str, Any]:
        """
        Create comprehensive report.
        
        Args:
            content: Report content
            format: Output format (html, markdown, pdf)
            
        Returns:
            Dictionary with report info and file path
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == "html":
            report_html = self._generate_html_report(content)
            filename = f"report_{timestamp}.html"
            filepath = os.path.join(self.output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_html)
        
        elif format == "markdown":
            report_md = self._generate_markdown_report(content)
            filename = f"report_{timestamp}.md"
            filepath = os.path.join(self.output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_md)
        
        else:
            raise ValueError(f"Unsupported report format: {format}")
        
        return {
            "type": "report",
            "format": format,
            "file_path": filepath,
            "timestamp": timestamp
        }
    
    def _generate_html_report(self, content: Dict[str, Any]) -> str:
        """Generate HTML report."""
        title = content.get('title', 'Research Report')
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Georgia, serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
        }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        h3 {{ color: #7f8c8d; }}
        .executive-summary {{
            background: #ecf0f1;
            padding: 20px;
            border-left: 5px solid #3498db;
            margin: 20px 0;
        }}
        .citation {{
            background: #f8f9fa;
            padding: 10px;
            margin: 10px 0;
            border-left: 3px solid #95a5a6;
        }}
        code {{
            background: #f4f4f4;
            padding: 2px 5px;
            font-family: 'Courier New', monospace;
        }}
        .metadata {{
            color: #7f8c8d;
            font-size: 0.9em;
            margin-top: 40px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
"""
        
        # Add sections
        for section_name, section_content in content.items():
            if section_name == 'title':
                continue
            
            html += f"\n<h2>{section_name.replace('_', ' ').title()}</h2>\n"
            
            if isinstance(section_content, list):
                html += "<ul>\n"
                for item in section_content:
                    html += f"<li>{item}</li>\n"
                html += "</ul>\n"
            elif isinstance(section_content, dict):
                for key, value in section_content.items():
                    html += f"<p><strong>{key}:</strong> {value}</p>\n"
            else:
                html += f"<p>{section_content}</p>\n"
        
        html += f"""
    <div class="metadata">
        Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    </div>
</body>
</html>
"""
        
        return html
    
    def _generate_markdown_report(self, content: Dict[str, Any]) -> str:
        """Generate Markdown report."""
        title = content.get('title', 'Research Report')
        
        md = f"# {title}\n\n"
        md += f"*Generated on {datetime.now().strftime('%B %d, %Y')}*\n\n"
        
        for section_name, section_content in content.items():
            if section_name == 'title':
                continue
            
            md += f"\n## {section_name.replace('_', ' ').title()}\n\n"
            
            if isinstance(section_content, list):
                for item in section_content:
                    md += f"- {item}\n"
                md += "\n"
            elif isinstance(section_content, dict):
                for key, value in section_content.items():
                    md += f"**{key}:** {value}\n\n"
            else:
                md += f"{section_content}\n\n"
        
        return md


# Convenience functions
async def generate_chart(data: Dict[str, Any], chart_type: str = "bar", 
                       title: str = "Chart") -> Dict[str, Any]:
    """Generate a chart."""
    generator = AssetGenerator()
    return await generator.generate_chart(data, chart_type, title)


async def create_dashboard(data: Dict[str, Any], title: str = "Dashboard") -> Dict[str, Any]:
    """Create a dashboard."""
    generator = AssetGenerator()
    return await generator.create_dashboard(data, title)


async def create_notebook(cells: List[Dict[str, Any]], 
                        title: str = "Research Notebook") -> Dict[str, Any]:
    """Create a Jupyter notebook."""
    generator = AssetGenerator()
    return await generator.create_notebook(cells, title)


__all__ = [
    'AssetGenerator',
    'generate_chart',
    'create_dashboard',
    'create_notebook'
]