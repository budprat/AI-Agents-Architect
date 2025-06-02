from typing import Dict, Optional, Any
import uuid
from datetime import datetime, timedelta
import logging
from .models import SessionData

logger = logging.getLogger(__name__)


class SessionManager:
    def __init__(self, timeout_seconds: int = 3600):
        self.sessions: Dict[str, SessionData] = {}
        self.timeout_seconds = timeout_seconds

    def create_session(self, user_id: str = None) -> SessionData:
        session_id = str(uuid.uuid4())
        user_id = user_id or str(uuid.uuid4())
        
        session = SessionData(
            session_id=session_id,
            user_id=user_id,
            context={},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        self.sessions[session_id] = session
        logger.info(f"Created session: {session_id} for user: {user_id}")
        return session

    def get_session(self, session_id: str) -> Optional[SessionData]:
        session = self.sessions.get(session_id)
        if session:
            # Check if session is expired
            if self._is_expired(session):
                self.delete_session(session_id)
                return None
            return session
        return None

    def update_session(self, session_id: str, context: Dict[str, Any]) -> Optional[SessionData]:
        session = self.get_session(session_id)
        if session:
            session.context.update(context)
            session.updated_at = datetime.utcnow()
            logger.info(f"Updated session: {session_id}")
            return session
        return None

    def delete_session(self, session_id: str) -> bool:
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
            return True
        return False

    def _is_expired(self, session: SessionData) -> bool:
        expiry_time = session.updated_at + timedelta(seconds=self.timeout_seconds)
        return datetime.utcnow() > expiry_time

    def cleanup_expired_sessions(self):
        expired_sessions = [
            sid for sid, session in self.sessions.items()
            if self._is_expired(session)
        ]
        for sid in expired_sessions:
            self.delete_session(sid)
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")