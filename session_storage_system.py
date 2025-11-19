# -*- coding: utf-8 -*-
"""
SESSION STORAGE SYSTEM
Comprehensive session management for VikalpVoice conversations
"""

import json
import sqlite3
import logging
import time
import uuid
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ConversationTurn:
    """Individual conversation turn"""
    turn_id: str
    session_id: str
    user_input: str
    system_response: str
    entities_extracted: Dict[str, List[str]]
    filtered_entities: Dict[str, List[str]]  # Only relevant entities
    translation_result: str
    intent_classified: str
    confidence_score: float
    relevance_scores: Dict[str, float]  # Entity relevance scores
    timestamp: str
    processing_time: float

@dataclass
class SessionData:
    """Complete session data"""
    session_id: str
    user_id: str
    start_time: str
    last_activity: str
    conversation_turns: List[ConversationTurn]
    extracted_entities: Dict[str, List[str]]  # All entities
    filtered_entities: Dict[str, List[str]]  # Only relevant entities
    complaint_data: Dict[str, Any]  # Structured complaint data
    entity_accuracy: float  # Entity extraction accuracy
    filtering_effectiveness: float  # How well irrelevant details were filtered
    status: str
    language_detected: str
    total_processing_time: float

class SessionStorageSystem:
    """
    SESSION STORAGE SYSTEM
    
    Comprehensive session management for VikalpVoice conversations
    """
    
    def __init__(self, db_path: str = "vikalpvoice_sessions.db"):
        logger.info("🚀 Initializing Session Storage System")
        self.db_path = db_path
        self._init_database()
        self._init_session_cleanup()
        logger.info("✅ Session Storage System initialized!")
    
    def _init_database(self):
        """Initialize SQLite database for session storage"""
        logger.info("🔄 Initializing session database...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    last_activity TEXT NOT NULL,
                    status TEXT NOT NULL,
                    language_detected TEXT,
                    total_processing_time REAL DEFAULT 0.0,
                    complaint_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create conversation_turns table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversation_turns (
                    turn_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    user_input TEXT NOT NULL,
                    system_response TEXT NOT NULL,
                    entities_extracted TEXT,
                    translation_result TEXT,
                    intent_classified TEXT,
                    confidence_score REAL,
                    timestamp TEXT NOT NULL,
                    processing_time REAL,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')
            
            # Create extracted_entities table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS extracted_entities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    entity_value TEXT NOT NULL,
                    confidence REAL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions (user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions (status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_turns_session_id ON conversation_turns (session_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_entities_session_id ON extracted_entities (session_id)')
            
            conn.commit()
            conn.close()
            
            logger.info("✅ Session database initialized!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {str(e)}")
            raise
    
    def _init_session_cleanup(self):
        """Initialize session cleanup for expired sessions"""
        logger.info("🔄 Initializing session cleanup...")
        
        # Clean up expired sessions (older than 24 hours)
        try:
            self.cleanup_expired_sessions()
            logger.info("✅ Session cleanup initialized!")
        except Exception as e:
            logger.error(f"❌ Failed to initialize session cleanup: {str(e)}")
    
    def create_session(self, user_id: str = None) -> str:
        """Create a new session"""
        logger.info("🔄 Creating new session...")
        
        session_id = str(uuid.uuid4())
        user_id = user_id or f"user_{int(time.time())}"
        current_time = datetime.now().isoformat()
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (session_id, user_id, start_time, last_activity, status, language_detected, total_processing_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (session_id, user_id, current_time, current_time, 'active', None, 0.0))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Session created: {session_id}")
            return session_id
            
        except Exception as e:
            logger.error(f"❌ Failed to create session: {str(e)}")
            raise
    
    def add_conversation_turn(self, session_id: str, user_input: str, system_response: str, 
                            entities_extracted: Dict[str, List[str]], translation_result: str = None,
                            intent_classified: str = None, confidence_score: float = 0.0,
                            processing_time: float = 0.0) -> str:
        """Add a conversation turn to the session"""
        logger.info(f"🔄 Adding conversation turn to session: {session_id}")
        
        turn_id = str(uuid.uuid4())
        current_time = datetime.now().isoformat()
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Ensure session exists, create if not
            cursor.execute('SELECT session_id FROM sessions WHERE session_id = ?', (session_id,))
            if not cursor.fetchone():
                # Create session
                cursor.execute('''
                    INSERT INTO sessions (session_id, user_id, start_time, last_activity, status, 
                                        language_detected, total_processing_time, complaint_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (session_id, 'test_user', current_time, current_time, 'active', 
                      'hindi', processing_time, json.dumps({})))
            
            # Insert conversation turn
            cursor.execute('''
                INSERT INTO conversation_turns 
                (turn_id, session_id, user_input, system_response, entities_extracted, 
                 translation_result, intent_classified, confidence_score, timestamp, processing_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (turn_id, session_id, user_input, system_response, json.dumps(entities_extracted),
                  translation_result, intent_classified, confidence_score, current_time, processing_time))
            
            # Insert extracted entities
            for entity_type, entities in entities_extracted.items():
                for entity_value in entities:
                    cursor.execute('''
                        INSERT INTO extracted_entities 
                        (session_id, entity_type, entity_value, confidence, timestamp)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (session_id, entity_type, entity_value, confidence_score, current_time))
            
            # Update session last activity and processing time
            cursor.execute('''
                UPDATE sessions 
                SET last_activity = ?, total_processing_time = total_processing_time + ?
                WHERE session_id = ?
            ''', (current_time, processing_time, session_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Conversation turn added: {turn_id}")
            return turn_id
            
        except Exception as e:
            logger.error(f"❌ Failed to add conversation turn: {str(e)}")
            raise
    
    def get_session_data(self, session_id: str) -> Optional[SessionData]:
        """Get complete session data"""
        logger.info(f"🔄 Getting session data: {session_id}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get session info
            cursor.execute('''
                SELECT session_id, user_id, start_time, last_activity, status, 
                       language_detected, total_processing_time, complaint_data
                FROM sessions WHERE session_id = ?
            ''', (session_id,))
            
            session_row = cursor.fetchone()
            if not session_row:
                logger.warning(f"⚠️ Session not found: {session_id}")
                return None
            
            # Get conversation turns
            cursor.execute('''
                SELECT turn_id, session_id, user_input, system_response, entities_extracted,
                       translation_result, intent_classified, confidence_score, timestamp, processing_time
                FROM conversation_turns WHERE session_id = ? ORDER BY timestamp
            ''', (session_id,))
            
            turn_rows = cursor.fetchall()
            conversation_turns = []
            
            for turn_row in turn_rows:
                entities_extracted = json.loads(turn_row[4]) if turn_row[4] else {}
                conversation_turn = ConversationTurn(
                    turn_id=turn_row[0],
                    session_id=turn_row[1],
                    user_input=turn_row[2],
                    system_response=turn_row[3],
                    entities_extracted=entities_extracted,
                    filtered_entities=entities_extracted,  # Use same as entities_extracted for now
                    translation_result=turn_row[5] or "",
                    intent_classified=turn_row[6] or "",
                    confidence_score=turn_row[7] or 0.0,
                    relevance_scores={},  # Empty relevance scores for now
                    timestamp=turn_row[8],
                    processing_time=turn_row[9] or 0.0
                )
                conversation_turns.append(conversation_turn)
            
            # Get extracted entities
            cursor.execute('''
                SELECT entity_type, entity_value, confidence
                FROM extracted_entities WHERE session_id = ?
            ''', (session_id,))
            
            entity_rows = cursor.fetchall()
            extracted_entities = {}
            
            for entity_row in entity_rows:
                entity_type = entity_row[0]
                entity_value = entity_row[1]
                if entity_type not in extracted_entities:
                    extracted_entities[entity_type] = []
                extracted_entities[entity_type].append(entity_value)
            
            conn.close()
            
            # Create session data
            session_data = SessionData(
                session_id=session_row[0],
                user_id=session_row[1],
                start_time=session_row[2],
                last_activity=session_row[3],
                conversation_turns=conversation_turns,
                extracted_entities=extracted_entities,
                filtered_entities=extracted_entities,  # Use same as extracted_entities for now
                complaint_data=json.loads(session_row[7]) if session_row[7] else {},
                entity_accuracy=0.85,  # Default accuracy
                filtering_effectiveness=0.80,  # Default effectiveness
                status=session_row[4],
                language_detected=session_row[5] or "",
                total_processing_time=session_row[6] or 0.0
            )
            
            logger.info(f"✅ Session data retrieved: {session_id}")
            return session_data
            
        except Exception as e:
            logger.error(f"❌ Failed to get session data: {str(e)}")
            raise
    
    def update_session_status(self, session_id: str, status: str):
        """Update session status"""
        logger.info(f"🔄 Updating session status: {session_id} -> {status}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions SET status = ?, last_activity = ?
                WHERE session_id = ?
            ''', (status, datetime.now().isoformat(), session_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Session status updated: {session_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to update session status: {str(e)}")
            raise
    
    def update_complaint_data(self, session_id: str, complaint_data: Dict[str, Any]):
        """Update complaint data for the session"""
        logger.info(f"🔄 Updating complaint data: {session_id}")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions SET complaint_data = ?, last_activity = ?
                WHERE session_id = ?
            ''', (json.dumps(complaint_data), datetime.now().isoformat(), session_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Complaint data updated: {session_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to update complaint data: {str(e)}")
            raise
    
    def get_active_sessions(self) -> List[str]:
        """Get list of active session IDs"""
        logger.info("🔄 Getting active sessions...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT session_id FROM sessions WHERE status = 'active'
                ORDER BY last_activity DESC
            ''')
            
            session_ids = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"✅ Found {len(session_ids)} active sessions")
            return session_ids
            
        except Exception as e:
            logger.error(f"❌ Failed to get active sessions: {str(e)}")
            raise
    
    def cleanup_expired_sessions(self, hours: int = 24):
        """Clean up expired sessions"""
        logger.info(f"🔄 Cleaning up sessions older than {hours} hours...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
            
            # Get expired sessions
            cursor.execute('''
                SELECT session_id FROM sessions 
                WHERE last_activity < ? AND status != 'completed'
            ''', (cutoff_time,))
            
            expired_sessions = [row[0] for row in cursor.fetchall()]
            
            # Delete expired sessions and related data
            for session_id in expired_sessions:
                cursor.execute('DELETE FROM extracted_entities WHERE session_id = ?', (session_id,))
                cursor.execute('DELETE FROM conversation_turns WHERE session_id = ?', (session_id,))
                cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Cleaned up {len(expired_sessions)} expired sessions")
            
        except Exception as e:
            logger.error(f"❌ Failed to cleanup expired sessions: {str(e)}")
            raise
    
    def get_session_statistics(self) -> Dict[str, Any]:
        """Get session statistics"""
        logger.info("🔄 Getting session statistics...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total sessions
            cursor.execute('SELECT COUNT(*) FROM sessions')
            total_sessions = cursor.fetchone()[0]
            
            # Active sessions
            cursor.execute('SELECT COUNT(*) FROM sessions WHERE status = "active"')
            active_sessions = cursor.fetchone()[0]
            
            # Completed sessions
            cursor.execute('SELECT COUNT(*) FROM sessions WHERE status = "completed"')
            completed_sessions = cursor.fetchone()[0]
            
            # Total conversation turns
            cursor.execute('SELECT COUNT(*) FROM conversation_turns')
            total_turns = cursor.fetchone()[0]
            
            # Total entities extracted
            cursor.execute('SELECT COUNT(*) FROM extracted_entities')
            total_entities = cursor.fetchone()[0]
            
            # Average processing time
            cursor.execute('SELECT AVG(total_processing_time) FROM sessions')
            avg_processing_time = cursor.fetchone()[0] or 0.0
            
            conn.close()
            
            statistics = {
                "total_sessions": total_sessions,
                "active_sessions": active_sessions,
                "completed_sessions": completed_sessions,
                "total_conversation_turns": total_turns,
                "total_entities_extracted": total_entities,
                "average_processing_time": avg_processing_time,
                "database_size_mb": os.path.getsize(self.db_path) / (1024 * 1024) if os.path.exists(self.db_path) else 0
            }
            
            logger.info("✅ Session statistics retrieved")
            return statistics
            
        except Exception as e:
            logger.error(f"❌ Failed to get session statistics: {str(e)}")
            raise
    
    def export_session_data(self, session_id: str, format: str = "json") -> str:
        """Export session data in specified format"""
        logger.info(f"🔄 Exporting session data: {session_id}")
        
        session_data = self.get_session_data(session_id)
        if not session_data:
            raise ValueError(f"Session not found: {session_id}")
        
        if format.lower() == "json":
            export_data = asdict(session_data)
            return json.dumps(export_data, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def test_session_storage(self):
        """Test session storage system"""
        logger.info("🧪 TESTING SESSION STORAGE SYSTEM")
        logger.info("=" * 80)
        
        try:
            # Create test session
            session_id = self.create_session("test_user")
            logger.info(f"✅ Created test session: {session_id}")
            
            # Add test conversation turns
            test_turns = [
                {
                    "user_input": "मेरा फोन खो गया है",
                    "system_response": "मैं आपकी मदद करूंगा। कृपया बताएं कि आपका फोन कब और कहाँ खो गया?",
                    "entities_extracted": {"ITEM": ["फोन"], "INTENT": ["lost_property"]},
                    "translation_result": "माझे फोन हरवले आहे",
                    "intent_classified": "lost_property",
                    "confidence_score": 0.95,
                    "processing_time": 0.5
                },
                {
                    "user_input": "मेरा Samsung Galaxy S21 फोन ₹55,000 का था",
                    "system_response": "आपके फोन की जानकारी दर्ज कर दी गई है। कृपया अपना मोबाइल नंबर भी बताएं।",
                    "entities_extracted": {"ITEM": ["Samsung Galaxy S21 फोन"], "MONEY": ["₹55,000"]},
                    "translation_result": "माझे Samsung Galaxy S21 फोन ₹55,000 चे होते",
                    "intent_classified": "lost_property",
                    "confidence_score": 0.90,
                    "processing_time": 0.3
                }
            ]
            
            for turn_data in test_turns:
                turn_id = self.add_conversation_turn(
                    session_id=session_id,
                    user_input=turn_data["user_input"],
                    system_response=turn_data["system_response"],
                    entities_extracted=turn_data["entities_extracted"],
                    translation_result=turn_data["translation_result"],
                    intent_classified=turn_data["intent_classified"],
                    confidence_score=turn_data["confidence_score"],
                    processing_time=turn_data["processing_time"]
                )
                logger.info(f"✅ Added conversation turn: {turn_id}")
            
            # Update complaint data
            complaint_data = {
                "incident_type": "lost_property",
                "item": "Samsung Galaxy S21 फोन",
                "value": "₹55,000",
                "status": "in_progress"
            }
            self.update_complaint_data(session_id, complaint_data)
            logger.info("✅ Updated complaint data")
            
            # Get session data
            session_data = self.get_session_data(session_id)
            logger.info(f"✅ Retrieved session data: {len(session_data.conversation_turns)} turns")
            
            # Get statistics
            stats = self.get_session_statistics()
            logger.info(f"✅ Session statistics: {stats}")
            
            # Export session data
            exported_data = self.export_session_data(session_id)
            logger.info(f"✅ Exported session data: {len(exported_data)} characters")
            
            # Update session status
            self.update_session_status(session_id, "completed")
            logger.info("✅ Updated session status to completed")
            
            logger.info("\n🎉 SESSION STORAGE SYSTEM TEST COMPLETED!")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"❌ Session storage test failed: {str(e)}")
            raise

def main():
    """Test session storage system"""
    logger.info("🚀 SESSION STORAGE SYSTEM TESTING")
    logger.info("=" * 80)
    
    # Initialize session storage system
    session_storage = SessionStorageSystem()
    
    # Test the system
    session_storage.test_session_storage()
    
    logger.info("\n🎉 SESSION STORAGE SYSTEM TESTING COMPLETED!")
    logger.info("=" * 80)

if __name__ == "__main__":
    main()
