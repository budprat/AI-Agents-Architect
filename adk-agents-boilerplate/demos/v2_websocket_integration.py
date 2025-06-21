"""
Master Architect V2.0 WebSocket Integration
Real-time features for the production demo
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime
import streamlit as st
from queue import Queue
import threading
import websocket
import ssl

@dataclass
class V2RealtimeEvent:
    """Real-time event for V2.0 features"""
    event_type: str  # 'emotional_change', 'progress_update', 'agent_recommendation', etc.
    data: Dict[str, Any]
    timestamp: float
    session_id: str
    
class V2WebSocketManager:
    """Manages WebSocket connections for V2.0 real-time features"""
    
    def __init__(self, url: Optional[str] = None):
        self.url = url or "ws://localhost:8000/ws/v2"
        self.ws: Optional[websocket.WebSocketApp] = None
        self.event_queue = Queue()
        self.callbacks: Dict[str, List[Callable]] = {}
        self.is_connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.thread: Optional[threading.Thread] = None
        
    def connect(self):
        """Establish WebSocket connection"""
        try:
            self.ws = websocket.WebSocketApp(
                self.url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )
            
            # Run WebSocket in separate thread
            self.thread = threading.Thread(
                target=self._run_websocket,
                daemon=True
            )
            self.thread.start()
            
        except Exception as e:
            st.error(f"WebSocket connection failed: {e}")
            self.is_connected = False
            
    def _run_websocket(self):
        """Run WebSocket connection"""
        try:
            self.ws.run_forever(
                sslopt={"cert_reqs": ssl.CERT_NONE},
                ping_interval=30,
                ping_timeout=10
            )
        except Exception as e:
            print(f"WebSocket error: {e}")
            
    def _on_open(self, ws):
        """Handle connection open"""
        self.is_connected = True
        self.reconnect_attempts = 0
        print("WebSocket connected")
        
        # Send initial handshake
        self.send_event(V2RealtimeEvent(
            event_type='handshake',
            data={'version': '2.0', 'capabilities': self._get_capabilities()},
            timestamp=time.time(),
            session_id=st.session_state.get('session_id', 'unknown')
        ))
        
    def _on_message(self, ws, message):
        """Handle incoming message"""
        try:
            data = json.loads(message)
            event = V2RealtimeEvent(
                event_type=data.get('type', 'unknown'),
                data=data.get('data', {}),
                timestamp=data.get('timestamp', time.time()),
                session_id=data.get('session_id', '')
            )
            
            # Add to queue
            self.event_queue.put(event)
            
            # Trigger callbacks
            self._trigger_callbacks(event)
            
        except json.JSONDecodeError:
            print(f"Invalid JSON message: {message}")
            
    def _on_error(self, ws, error):
        """Handle connection error"""
        print(f"WebSocket error: {error}")
        self.is_connected = False
        
    def _on_close(self, ws, close_status_code, close_msg):
        """Handle connection close"""
        self.is_connected = False
        print(f"WebSocket closed: {close_status_code} - {close_msg}")
        
        # Attempt reconnection
        if self.reconnect_attempts < self.max_reconnect_attempts:
            self.reconnect_attempts += 1
            time.sleep(2 ** self.reconnect_attempts)  # Exponential backoff
            self.connect()
            
    def send_event(self, event: V2RealtimeEvent):
        """Send event through WebSocket"""
        if self.is_connected and self.ws:
            try:
                message = json.dumps({
                    'type': event.event_type,
                    'data': event.data,
                    'timestamp': event.timestamp,
                    'session_id': event.session_id
                })
                self.ws.send(message)
            except Exception as e:
                print(f"Error sending event: {e}")
                
    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to specific event type"""
        if event_type not in self.callbacks:
            self.callbacks[event_type] = []
        self.callbacks[event_type].append(callback)
        
    def unsubscribe(self, event_type: str, callback: Callable):
        """Unsubscribe from event type"""
        if event_type in self.callbacks:
            self.callbacks[event_type].remove(callback)
            
    def _trigger_callbacks(self, event: V2RealtimeEvent):
        """Trigger callbacks for event"""
        # Global callbacks
        for callback in self.callbacks.get('*', []):
            callback(event)
            
        # Specific callbacks
        for callback in self.callbacks.get(event.event_type, []):
            callback(event)
            
    def get_events(self) -> List[V2RealtimeEvent]:
        """Get all pending events"""
        events = []
        while not self.event_queue.empty():
            events.append(self.event_queue.get())
        return events
        
    def _get_capabilities(self) -> List[str]:
        """Get V2.0 capabilities"""
        return [
            'emotional_intelligence',
            'agent_recommendation',
            'sacred_continuity',
            'ethical_scaffolding',
            'dynamic_formatting',
            'progress_tracking'
        ]
        
    def close(self):
        """Close WebSocket connection"""
        if self.ws:
            self.ws.close()
            

class V2RealtimeFeatures:
    """Real-time features for V2.0 demo"""
    
    def __init__(self, ws_manager: V2WebSocketManager):
        self.ws_manager = ws_manager
        self._setup_subscriptions()
        
    def _setup_subscriptions(self):
        """Setup event subscriptions"""
        self.ws_manager.subscribe('emotional_change', self._handle_emotional_change)
        self.ws_manager.subscribe('agent_activity', self._handle_agent_activity)
        self.ws_manager.subscribe('progress_update', self._handle_progress_update)
        self.ws_manager.subscribe('safety_alert', self._handle_safety_alert)
        
    def _handle_emotional_change(self, event: V2RealtimeEvent):
        """Handle emotional state change"""
        # Update session state
        if 'conversation_context' in st.session_state:
            st.session_state.conversation_context['emotional_state'] = event.data.get('new_state')
            st.session_state.conversation_context['emotional_confidence'] = event.data.get('confidence', 0.5)
            
    def _handle_agent_activity(self, event: V2RealtimeEvent):
        """Handle agent activity update"""
        # Could update agent load metrics, active agents, etc.
        pass
        
    def _handle_progress_update(self, event: V2RealtimeEvent):
        """Handle progress update"""
        if 'agent_creation_state' in st.session_state:
            st.session_state.agent_creation_state['phase'] = event.data.get('phase', 0)
            st.session_state.agent_creation_state['phase_progress'] = event.data.get('progress', 0)
            
    def _handle_safety_alert(self, event: V2RealtimeEvent):
        """Handle safety alert"""
        # Could show notification, update safety status, etc.
        alert_level = event.data.get('level', 'info')
        message = event.data.get('message', '')
        
        if alert_level == 'critical':
            st.error(f"🛡️ Safety Alert: {message}")
        elif alert_level == 'warning':
            st.warning(f"⚠️ Safety Notice: {message}")
            
    def broadcast_emotional_state(self, state: str, confidence: float = 0.5):
        """Broadcast emotional state change"""
        self.ws_manager.send_event(V2RealtimeEvent(
            event_type='emotional_change',
            data={
                'new_state': state,
                'confidence': confidence,
                'timestamp': datetime.now().isoformat()
            },
            timestamp=time.time(),
            session_id=st.session_state.get('session_id', 'unknown')
        ))
        
    def broadcast_progress(self, phase: int, progress: float, message: str = ""):
        """Broadcast progress update"""
        self.ws_manager.send_event(V2RealtimeEvent(
            event_type='progress_update',
            data={
                'phase': phase,
                'progress': progress,
                'message': message,
                'timestamp': datetime.now().isoformat()
            },
            timestamp=time.time(),
            session_id=st.session_state.get('session_id', 'unknown')
        ))
        
    def request_agent_recommendation(self, prompt: str, context: Dict[str, Any]):
        """Request agent recommendation"""
        self.ws_manager.send_event(V2RealtimeEvent(
            event_type='recommendation_request',
            data={
                'prompt': prompt,
                'context': context,
                'timestamp': datetime.now().isoformat()
            },
            timestamp=time.time(),
            session_id=st.session_state.get('session_id', 'unknown')
        ))
        
    def broadcast_safety_check(self, content: str, domain: str, result: Dict[str, Any]):
        """Broadcast safety check result"""
        self.ws_manager.send_event(V2RealtimeEvent(
            event_type='safety_check',
            data={
                'content': content[:200],  # Truncate for privacy
                'domain': domain,
                'result': result,
                'timestamp': datetime.now().isoformat()
            },
            timestamp=time.time(),
            session_id=st.session_state.get('session_id', 'unknown')
        ))


def create_realtime_dashboard(ws_manager: V2WebSocketManager):
    """Create real-time dashboard component"""
    
    # Connection status
    status_color = "#48bb78" if ws_manager.is_connected else "#f56565"
    status_text = "Connected" if ws_manager.is_connected else "Disconnected"
    
    st.markdown(f"""
    <div style="position: fixed; top: 20px; right: 20px; z-index: 1000; 
              background: white; padding: 10px 20px; border-radius: 20px; 
              box-shadow: 0 2px 10px rgba(0,0,0,0.1); display: flex; 
              align-items: center; gap: 10px;">
        <div style="width: 10px; height: 10px; border-radius: 50%; 
                  background: {status_color}; animation: pulse 2s infinite;"></div>
        <span style="font-size: 14px; font-weight: 600;">WebSocket: {status_text}</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Process events
    events = ws_manager.get_events()
    for event in events:
        # Handle events and update UI accordingly
        pass


def initialize_websocket_features():
    """Initialize WebSocket features for demo"""
    if 'ws_manager' not in st.session_state:
        # Create WebSocket manager
        st.session_state.ws_manager = V2WebSocketManager()
        
        # Try to connect
        try:
            st.session_state.ws_manager.connect()
        except Exception as e:
            # Fallback to non-WebSocket mode
            st.warning("WebSocket connection unavailable. Running in offline mode.")
            
        # Create real-time features handler
        st.session_state.realtime_features = V2RealtimeFeatures(st.session_state.ws_manager)
        
    return st.session_state.get('realtime_features')


# Example usage in Streamlit app
def demo_websocket_integration():
    """Demo WebSocket integration"""
    st.title("V2.0 WebSocket Integration Demo")
    
    # Initialize WebSocket
    realtime = initialize_websocket_features()
    
    # Create real-time dashboard
    if 'ws_manager' in st.session_state:
        create_realtime_dashboard(st.session_state.ws_manager)
    
    # Test controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Simulate Emotional Change"):
            if realtime:
                realtime.broadcast_emotional_state("excited", 0.85)
                st.success("Emotional state broadcasted!")
                
    with col2:
        if st.button("Update Progress"):
            if realtime:
                realtime.broadcast_progress(5, 0.75, "Testing agent capabilities...")
                st.success("Progress update sent!")
                
    with col3:
        if st.button("Trigger Safety Check"):
            if realtime:
                realtime.broadcast_safety_check(
                    "Test content",
                    "general",
                    {"score": 0.95, "risks": []}
                )
                st.success("Safety check broadcasted!")
    
    # Event log
    st.markdown("### Real-time Event Log")
    
    if 'event_log' not in st.session_state:
        st.session_state.event_log = []
        
    # Display recent events
    for event in st.session_state.event_log[-10:]:
        st.text(f"[{event['time']}] {event['type']}: {event['message']}")


if __name__ == "__main__":
    demo_websocket_integration()