#!/usr/bin/env python3
"""
Visual Conversation Progress Tracker for Master Architect V2.0
Advanced progress visualization with emotional intelligence integration
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import math

try:
    from conversational_requirement_analyzer_enhanced import ConversationStage, ConversationTone
    from conversation_tone_manager import EmotionalContext
    enhanced_imports = True
except ImportError:
    from conversational_requirement_analyzer import ConversationStage
    enhanced_imports = False


class ProgressVisualizationType(Enum):
    """Types of progress visualizations"""
    CIRCULAR_PROGRESS = "circular"
    LINEAR_TIMELINE = "linear"
    EMOTIONAL_JOURNEY = "emotional"
    CAPABILITY_BUILDING = "capability"
    ENGAGEMENT_FLOW = "engagement"
    DECISION_TREE = "decision_tree"


@dataclass
class ProgressSnapshot:
    """Snapshot of conversation progress at a point in time"""
    timestamp: datetime
    stage: ConversationStage
    stage_progress: float
    overall_progress: float
    emotional_state: Dict[str, Any]
    collected_data_count: int
    user_engagement: float
    tone_adaptations: int
    clarifications_requested: int
    confidence_level: float


@dataclass
class VisualizationConfig:
    """Configuration for progress visualizations"""
    show_emotional_overlay: bool = True
    show_engagement_metrics: bool = True
    show_tone_adaptations: bool = True
    animation_enabled: bool = True
    color_scheme: str = "emotional"  # emotional, professional, vibrant
    size: str = "medium"  # small, medium, large
    update_frequency: str = "real_time"  # real_time, on_stage_change, manual


class VisualConversationProgressTracker:
    """
    Advanced visual progress tracking with emotional intelligence
    """
    
    def __init__(self, config: Optional[VisualizationConfig] = None):
        self.config = config or VisualizationConfig()
        self.progress_history: List[ProgressSnapshot] = []
        self.current_snapshot: Optional[ProgressSnapshot] = None
        
        # Color schemes
        self.color_schemes = {
            "emotional": {
                "primary": "#667eea",
                "secondary": "#764ba2", 
                "success": "#28a745",
                "warning": "#ffc107",
                "danger": "#dc3545",
                "info": "#17a2b8",
                "background": "#f8f9fa"
            },
            "professional": {
                "primary": "#2c3e50",
                "secondary": "#3498db",
                "success": "#27ae60",
                "warning": "#f39c12",
                "danger": "#e74c3c",
                "info": "#8e44ad",
                "background": "#ecf0f1"
            },
            "vibrant": {
                "primary": "#ff6b6b",
                "secondary": "#4ecdc4",
                "success": "#45b7d1",
                "warning": "#f9ca24",
                "danger": "#f0932b",
                "info": "#a55eea",
                "background": "#f1f2f6"
            }
        }
        
    def update_progress(self, 
                       stage: ConversationStage,
                       stage_progress: float,
                       overall_progress: float,
                       emotional_state: Dict[str, Any] = None,
                       collected_data_count: int = 0,
                       user_engagement: float = 0.5,
                       tone_adaptations: int = 0,
                       clarifications_requested: int = 0,
                       confidence_level: float = 0.5) -> None:
        """Update progress tracking with new data"""
        
        snapshot = ProgressSnapshot(
            timestamp=datetime.now(),
            stage=stage,
            stage_progress=stage_progress,
            overall_progress=overall_progress,
            emotional_state=emotional_state or {},
            collected_data_count=collected_data_count,
            user_engagement=user_engagement,
            tone_adaptations=tone_adaptations,
            clarifications_requested=clarifications_requested,
            confidence_level=confidence_level
        )
        
        self.progress_history.append(snapshot)
        self.current_snapshot = snapshot
    
    def render_circular_progress(self, container=None) -> None:
        """Render circular progress visualization"""
        if not self.current_snapshot:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Create circular progress chart
        fig = go.Figure()
        
        # Background circle
        fig.add_trace(go.Scatter(
            x=[0], y=[0],
            mode='markers',
            marker=dict(
                size=200,
                color=colors["background"],
                line=dict(width=8, color=colors["primary"])
            ),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Progress arc
        progress = self.current_snapshot.overall_progress / 100
        angle_end = 2 * math.pi * progress - math.pi/2
        
        theta = [i * 2 * math.pi / 100 for i in range(int(progress * 100) + 1)]
        x = [math.cos(t - math.pi/2) for t in theta]
        y = [math.sin(t - math.pi/2) for t in theta]
        
        fig.add_trace(go.Scatter(
            x=x, y=y,
            mode='lines',
            line=dict(
                width=12,
                color=colors["success"] if progress > 0.8 else colors["info"] if progress > 0.5 else colors["warning"]
            ),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Center text
        fig.add_annotation(
            x=0, y=0.1,
            text=f"{self.current_snapshot.overall_progress:.0f}%",
            showarrow=False,
            font=dict(size=24, color=colors["primary"], family="Arial Black"),
            align="center"
        )
        
        fig.add_annotation(
            x=0, y=-0.15,
            text=f"Stage {self.current_snapshot.stage.value}/8",
            showarrow=False,
            font=dict(size=14, color=colors["secondary"]),
            align="center"
        )
        
        # Emotional state indicator
        if self.config.show_emotional_overlay and self.current_snapshot.emotional_state:
            emotion = self.current_snapshot.emotional_state.get("dominant_emotion", "neutral")
            emotion_emoji = {
                "excited": "😊", "frustrated": "😤", "confused": "🤔",
                "anxious": "😰", "confident": "😎", "uncertain": "🤷",
                "neutral": "😐"
            }.get(emotion, "😐")
            
            fig.add_annotation(
                x=0, y=-0.4,
                text=emotion_emoji,
                showarrow=False,
                font=dict(size=20),
                align="center"
            )
        
        fig.update_layout(
            showlegend=False,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5]),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=300,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_linear_timeline(self, container=None) -> None:
        """Render linear timeline visualization"""
        if not self.progress_history:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Prepare data
        stages = [
            "Initial Greeting", "Problem Discovery", "Context Gathering",
            "Goal Clarification", "Constraint Identification", "Success Criteria", 
            "First Principles", "Agent Mapping"
        ]
        
        current_stage = self.current_snapshot.stage.value if self.current_snapshot else 1
        
        # Create timeline
        fig = go.Figure()
        
        # Add completed stages
        for i in range(min(current_stage, len(stages))):
            color = colors["success"] if i < current_stage - 1 else colors["info"]
            
            fig.add_trace(go.Scatter(
                x=[i], y=[0],
                mode='markers',
                marker=dict(
                    size=20,
                    color=color,
                    line=dict(width=3, color=colors["primary"])
                ),
                name=stages[i],
                hovertemplate=f"<b>{stages[i]}</b><br>Stage {i+1}/8<extra></extra>"
            ))
            
            # Add stage labels
            fig.add_annotation(
                x=i, y=0.15,
                text=f"{i+1}",
                showarrow=False,
                font=dict(size=12, color="white"),
                align="center"
            )
            
            # Add connecting lines
            if i < len(stages) - 1:
                line_color = colors["success"] if i < current_stage - 1 else colors["background"]
                fig.add_shape(
                    type="line",
                    x0=i+0.1, y0=0, x1=i+0.9, y1=0,
                    line=dict(color=line_color, width=4)
                )
        
        # Add emotional journey overlay
        if self.config.show_emotional_overlay and len(self.progress_history) > 1:
            emotional_timeline = []
            stage_positions = []
            
            for snapshot in self.progress_history:
                if snapshot.emotional_state:
                    stress_level = snapshot.emotional_state.get("stress_level", 0.0)
                    emotional_timeline.append(stress_level)
                    stage_positions.append(snapshot.stage.value - 1)
            
            if emotional_timeline:
                fig.add_trace(go.Scatter(
                    x=stage_positions,
                    y=[-0.5 + (stress * 0.3) for stress in emotional_timeline],
                    mode='lines',
                    line=dict(color=colors["warning"], width=2, dash="dot"),
                    name="Stress Level",
                    hovertemplate="Stress: %{y:.1%}<extra></extra>"
                ))
        
        fig.update_layout(
            title="Conversation Progress Timeline",
            xaxis=dict(
                tickmode='array',
                tickvals=list(range(len(stages))),
                ticktext=[f"Stage {i+1}" for i in range(len(stages))],
                range=[-0.5, len(stages)-0.5]
            ),
            yaxis=dict(range=[-0.8, 0.4], showticklabels=False),
            height=200,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_emotional_journey(self, container=None) -> None:
        """Render emotional journey visualization"""
        if not enhanced_imports or len(self.progress_history) < 2:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Prepare emotional data
        timestamps = []
        stress_levels = []
        engagement_levels = []
        emotions = []
        stage_numbers = []
        
        for snapshot in self.progress_history:
            timestamps.append(snapshot.timestamp)
            stress_levels.append(snapshot.emotional_state.get("stress_level", 0.0))
            engagement_levels.append(snapshot.user_engagement)
            emotions.append(snapshot.emotional_state.get("dominant_emotion", "neutral"))
            stage_numbers.append(snapshot.stage.value)
        
        # Create emotional journey chart
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=("Emotional State Over Time", "Engagement & Stress Levels"),
            vertical_spacing=0.15
        )
        
        # Emotional state heatmap
        emotion_values = {
            "excited": 1.0, "confident": 0.8, "neutral": 0.5,
            "uncertain": 0.3, "confused": 0.2, "frustrated": 0.1, "anxious": 0.0
        }
        
        emotional_scores = [emotion_values.get(emotion, 0.5) for emotion in emotions]
        
        fig.add_trace(
            go.Scatter(
                x=list(range(len(timestamps))),
                y=emotional_scores,
                mode='lines+markers',
                fill='tonexty',
                name='Emotional State',
                line=dict(color=colors["info"], width=3),
                marker=dict(size=8, color=emotional_scores, colorscale='RdYlGn'),
                hovertemplate="<b>%{text}</b><br>Emotional Score: %{y:.2f}<extra></extra>",
                text=emotions
            ),
            row=1, col=1
        )
        
        # Stress and engagement levels
        fig.add_trace(
            go.Scatter(
                x=list(range(len(timestamps))),
                y=stress_levels,
                mode='lines',
                name='Stress Level',
                line=dict(color=colors["danger"], width=2),
                hovertemplate="Stress: %{y:.1%}<extra></extra>"
            ),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=list(range(len(timestamps))),
                y=engagement_levels,
                mode='lines',
                name='Engagement',
                line=dict(color=colors["success"], width=2),
                hovertemplate="Engagement: %{y:.1%}<extra></extra>"
            ),
            row=2, col=1
        )
        
        # Add stage markers
        for i, stage_num in enumerate(stage_numbers):
            if i == 0 or stage_num != stage_numbers[i-1]:
                fig.add_vline(
                    x=i,
                    line=dict(color=colors["primary"], width=1, dash="dash"),
                    annotation_text=f"Stage {stage_num}",
                    row=2, col=1
                )
        
        fig.update_layout(
            height=400,
            showlegend=True,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_capability_building(self, container=None) -> None:
        """Render capability building visualization"""
        if not self.current_snapshot:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Define capabilities that build through conversation
        capabilities = {
            "Problem Understanding": min(self.current_snapshot.stage.value / 2.0, 1.0),
            "Context Awareness": min(max(self.current_snapshot.stage.value - 2, 0) / 2.0, 1.0),
            "Goal Clarity": min(max(self.current_snapshot.stage.value - 3, 0) / 2.0, 1.0),
            "Constraint Recognition": min(max(self.current_snapshot.stage.value - 4, 0) / 2.0, 1.0),
            "Success Metrics": min(max(self.current_snapshot.stage.value - 5, 0) / 2.0, 1.0),
            "Deep Analysis": min(max(self.current_snapshot.stage.value - 6, 0) / 2.0, 1.0),
            "Agent Matching": min(max(self.current_snapshot.stage.value - 7, 0) / 1.0, 1.0)
        }
        
        # Add emotional intelligence boost
        if enhanced_imports and self.current_snapshot.emotional_state:
            engagement_boost = self.current_snapshot.user_engagement * 0.2
            for cap in capabilities:
                capabilities[cap] = min(capabilities[cap] + engagement_boost, 1.0)
        
        # Create radar chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=list(capabilities.values()),
            theta=list(capabilities.keys()),
            fill='toself',
            name='Current Capabilities',
            line=dict(color=colors["primary"], width=2),
            fillcolor=f"rgba{tuple(list(px.colors.hex_to_rgb(colors['primary'])) + [0.3])}"
        ))
        
        # Add target capabilities (full circle)
        fig.add_trace(go.Scatterpolar(
            r=[1.0] * len(capabilities),
            theta=list(capabilities.keys()),
            fill='toself',
            name='Target Capabilities',
            line=dict(color=colors["secondary"], width=1, dash="dash"),
            fillcolor=f"rgba{tuple(list(px.colors.hex_to_rgb(colors['secondary'])) + [0.1])}"
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1],
                    tickvals=[0.2, 0.4, 0.6, 0.8, 1.0],
                    ticktext=["20%", "40%", "60%", "80%", "100%"]
                )
            ),
            showlegend=True,
            title="Capability Building Progress",
            height=400
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_engagement_flow(self, container=None) -> None:
        """Render engagement flow visualization"""
        if len(self.progress_history) < 2:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Prepare engagement data
        engagement_data = []
        for i, snapshot in enumerate(self.progress_history):
            engagement_data.append({
                "step": i + 1,
                "engagement": snapshot.user_engagement,
                "clarifications": snapshot.clarifications_requested,
                "confidence": snapshot.confidence_level,
                "stage": snapshot.stage.value
            })
        
        df = pd.DataFrame(engagement_data)
        
        # Create engagement flow chart
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=("Engagement Flow", "Confidence Building"),
            specs=[[{"secondary_y": True}, {"secondary_y": False}]]
        )
        
        # Engagement over time
        fig.add_trace(
            go.Scatter(
                x=df["step"],
                y=df["engagement"],
                mode='lines+markers',
                name='Engagement',
                line=dict(color=colors["success"], width=3),
                marker=dict(size=8)
            ),
            row=1, col=1
        )
        
        # Clarifications as secondary axis
        fig.add_trace(
            go.Bar(
                x=df["step"],
                y=df["clarifications"],
                name='Clarifications',
                marker_color=colors["warning"],
                opacity=0.6
            ),
            row=1, col=1, secondary_y=True
        )
        
        # Confidence building
        fig.add_trace(
            go.Scatter(
                x=df["step"],
                y=df["confidence"],
                mode='lines+markers',
                name='Confidence',
                line=dict(color=colors["info"], width=3),
                fill='tonexty'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=300,
            showlegend=True,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_decision_tree_progress(self, container=None) -> None:
        """Render decision tree progress visualization"""
        if not self.current_snapshot:
            return
        
        colors = self.color_schemes[self.config.color_scheme]
        
        # Create decision tree structure
        decision_nodes = {
            1: {"name": "Initial Problem", "x": 0.5, "y": 1.0, "completed": self.current_snapshot.stage.value >= 1},
            2: {"name": "Root Cause", "x": 0.3, "y": 0.8, "completed": self.current_snapshot.stage.value >= 2},
            3: {"name": "Context", "x": 0.7, "y": 0.8, "completed": self.current_snapshot.stage.value >= 3},
            4: {"name": "Goals", "x": 0.2, "y": 0.6, "completed": self.current_snapshot.stage.value >= 4},
            5: {"name": "Constraints", "x": 0.5, "y": 0.6, "completed": self.current_snapshot.stage.value >= 5},
            6: {"name": "Success", "x": 0.8, "y": 0.6, "completed": self.current_snapshot.stage.value >= 6},
            7: {"name": "Analysis", "x": 0.35, "y": 0.4, "completed": self.current_snapshot.stage.value >= 7},
            8: {"name": "Matching", "x": 0.65, "y": 0.4, "completed": self.current_snapshot.stage.value >= 8}
        }
        
        # Create connections
        connections = [
            (1, 2), (1, 3), (2, 4), (2, 5), (3, 5), (3, 6), (4, 7), (5, 7), (5, 8), (6, 8)
        ]
        
        fig = go.Figure()
        
        # Add connections
        for start, end in connections:
            start_node = decision_nodes[start]
            end_node = decision_nodes[end]
            
            line_color = colors["success"] if start_node["completed"] and end_node["completed"] else colors["background"]
            
            fig.add_trace(go.Scatter(
                x=[start_node["x"], end_node["x"]],
                y=[start_node["y"], end_node["y"]],
                mode='lines',
                line=dict(color=line_color, width=2),
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Add nodes
        for node_id, node in decision_nodes.items():
            color = colors["success"] if node["completed"] else colors["background"]
            border_color = colors["primary"]
            
            fig.add_trace(go.Scatter(
                x=[node["x"]],
                y=[node["y"]],
                mode='markers+text',
                marker=dict(
                    size=30,
                    color=color,
                    line=dict(width=3, color=border_color)
                ),
                text=node["name"],
                textposition="bottom center",
                showlegend=False,
                hovertemplate=f"<b>{node['name']}</b><br>{'Completed' if node['completed'] else 'Pending'}<extra></extra>"
            ))
        
        fig.update_layout(
            title="Decision Tree Progress",
            xaxis=dict(range=[0, 1], showgrid=False, showticklabels=False),
            yaxis=dict(range=[0.2, 1.1], showgrid=False, showticklabels=False),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        
        if container:
            container.plotly_chart(fig, use_container_width=True)
        else:
            st.plotly_chart(fig, use_container_width=True)
    
    def render_progress_dashboard(self) -> None:
        """Render comprehensive progress dashboard"""
        st.markdown("## 📊 Visual Conversation Progress Dashboard")
        
        if not self.current_snapshot:
            st.info("Start a conversation to see progress visualizations.")
            return
        
        # Top metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Overall Progress",
                f"{self.current_snapshot.overall_progress:.0f}%",
                delta=f"Stage {self.current_snapshot.stage.value}/8"
            )
        
        with col2:
            engagement_color = "normal"
            if self.current_snapshot.user_engagement > 0.7:
                engagement_color = "off"
            elif self.current_snapshot.user_engagement < 0.3:
                engagement_color = "inverse"
                
            st.metric(
                "Engagement",
                f"{self.current_snapshot.user_engagement:.1%}",
                delta="High" if self.current_snapshot.user_engagement > 0.7 else "Low" if self.current_snapshot.user_engagement < 0.3 else "Good",
                delta_color=engagement_color
            )
        
        with col3:
            st.metric(
                "Data Collected",
                f"{self.current_snapshot.collected_data_count}",
                delta=f"{self.current_snapshot.tone_adaptations} tone adaptations"
            )
        
        with col4:
            confidence_color = "normal"
            if self.current_snapshot.confidence_level > 0.7:
                confidence_color = "off"
            elif self.current_snapshot.confidence_level < 0.3:
                confidence_color = "inverse"
                
            st.metric(
                "Confidence",
                f"{self.current_snapshot.confidence_level:.1%}",
                delta="High" if self.current_snapshot.confidence_level > 0.7 else "Building",
                delta_color=confidence_color
            )
        
        # Main visualization tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎯 Progress Overview", 
            "🎭 Emotional Journey", 
            "🧩 Capability Building", 
            "🌊 Engagement Flow"
        ])
        
        with tab1:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.markdown("### Circular Progress")
                self.render_circular_progress()
            with col2:
                st.markdown("### Timeline")
                self.render_linear_timeline()
        
        with tab2:
            if enhanced_imports:
                self.render_emotional_journey()
            else:
                st.info("Emotional journey visualization requires enhanced imports.")
        
        with tab3:
            self.render_capability_building()
        
        with tab4:
            col1, col2 = st.columns([2, 1])
            with col1:
                self.render_engagement_flow()
            with col2:
                st.markdown("### Decision Tree")
                self.render_decision_tree_progress()
    
    def export_progress_data(self) -> Dict[str, Any]:
        """Export progress data for analysis"""
        return {
            "session_id": datetime.now().isoformat(),
            "total_snapshots": len(self.progress_history),
            "current_progress": self.current_snapshot.overall_progress if self.current_snapshot else 0,
            "final_stage": self.current_snapshot.stage.value if self.current_snapshot else 0,
            "average_engagement": sum(s.user_engagement for s in self.progress_history) / len(self.progress_history) if self.progress_history else 0,
            "total_clarifications": sum(s.clarifications_requested for s in self.progress_history),
            "tone_adaptations": sum(s.tone_adaptations for s in self.progress_history),
            "progress_history": [
                {
                    "timestamp": s.timestamp.isoformat(),
                    "stage": s.stage.value,
                    "progress": s.overall_progress,
                    "engagement": s.user_engagement,
                    "emotional_state": s.emotional_state
                }
                for s in self.progress_history
            ]
        }


# Integration helper functions for Streamlit apps
def initialize_progress_tracker(config: Optional[VisualizationConfig] = None) -> VisualConversationProgressTracker:
    """Initialize progress tracker in Streamlit session state"""
    if 'progress_tracker' not in st.session_state:
        st.session_state.progress_tracker = VisualConversationProgressTracker(config)
    return st.session_state.progress_tracker


def update_conversation_progress(
    stage: ConversationStage,
    stage_progress: float,
    overall_progress: float,
    **kwargs
) -> None:
    """Update conversation progress in session state"""
    if 'progress_tracker' in st.session_state:
        st.session_state.progress_tracker.update_progress(
            stage=stage,
            stage_progress=stage_progress,
            overall_progress=overall_progress,
            **kwargs
        )


def render_progress_sidebar() -> None:
    """Render progress visualization in sidebar"""
    if 'progress_tracker' in st.session_state:
        with st.sidebar:
            st.markdown("### 📈 Progress")
            st.session_state.progress_tracker.render_circular_progress()
            
            if st.session_state.progress_tracker.current_snapshot:
                snapshot = st.session_state.progress_tracker.current_snapshot
                
                # Quick stats
                st.markdown("**Quick Stats:**")
                st.markdown(f"• Stage: {snapshot.stage.value}/8")
                st.markdown(f"• Engagement: {snapshot.user_engagement:.1%}")
                
                if enhanced_imports and snapshot.emotional_state:
                    emotion = snapshot.emotional_state.get("dominant_emotion", "neutral")
                    st.markdown(f"• Emotion: {emotion.title()}")


# Example usage function
def demo_progress_tracker():
    """Demo function showing progress tracker usage"""
    st.title("🎯 Visual Conversation Progress Tracker Demo")
    
    # Initialize tracker
    config = VisualizationConfig(
        show_emotional_overlay=True,
        show_engagement_metrics=True,
        animation_enabled=True,
        color_scheme="emotional"
    )
    
    tracker = initialize_progress_tracker(config)
    
    # Simulate progress updates
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Simulate Stage Progress"):
            # Simulate conversation progress
            for stage_num in range(1, 9):
                stage = ConversationStage(stage_num)
                progress = (stage_num / 8) * 100
                engagement = 0.5 + (stage_num * 0.05)  # Increasing engagement
                confidence = min(stage_num * 0.15, 1.0)  # Building confidence
                
                emotional_state = {
                    "dominant_emotion": ["uncertain", "confused", "focused", "confident", "analytical", "engaged", "excited", "satisfied"][stage_num - 1],
                    "stress_level": max(0.8 - (stage_num * 0.1), 0.1),  # Decreasing stress
                    "engagement_level": engagement
                }
                
                tracker.update_progress(
                    stage=stage,
                    stage_progress=100.0,
                    overall_progress=progress,
                    emotional_state=emotional_state,
                    collected_data_count=stage_num * 2,
                    user_engagement=engagement,
                    tone_adaptations=max(0, stage_num - 3),
                    clarifications_requested=max(0, 5 - stage_num),
                    confidence_level=confidence
                )
            
            st.success("Progress simulation completed!")
            st.rerun()
    
    with col2:
        if st.button("Reset Progress"):
            if 'progress_tracker' in st.session_state:
                del st.session_state.progress_tracker
            st.success("Progress reset!")
            st.rerun()
    
    with col3:
        if st.button("Export Data"):
            if tracker.progress_history:
                data = tracker.export_progress_data()
                st.download_button(
                    "Download Progress Data",
                    data=json.dumps(data, indent=2),
                    file_name="conversation_progress.json",
                    mime="application/json"
                )
    
    # Render dashboard
    tracker.render_progress_dashboard()


if __name__ == "__main__":
    demo_progress_tracker()