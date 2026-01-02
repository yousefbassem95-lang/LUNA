"""Session management for resuming interrupted attacks."""

import json
import os
from datetime import datetime

class SessionManager:
    def __init__(self, session_dir="sessions"):
        self.session_dir = session_dir
        os.makedirs(session_dir, exist_ok=True)
        self.current_session = None
    
    def create_session(self, target, attack_method):
        """Create a new attack session."""
        session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        session_file = os.path.join(self.session_dir, f"session_{session_id}.json")
        
        session_data = {
            'session_id': session_id,
            'target': target,
            'attack_method': attack_method,
            'started': datetime.now().isoformat(),
            'status': 'in_progress',
            'progress': {
                'hash_captured': False,
                'wordlist_generated': False,
                'cracking_started': False,
                'passwords_tested': 0
            }
        }
        
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        self.current_session = session_file
        return session_file
    
    def update_session(self, **kwargs):
        """Update current session progress."""
        if not self.current_session or not os.path.exists(self.current_session):
            return
        
        with open(self.current_session, 'r') as f:
            session_data = json.load(f)
        
        # Update progress
        for key, value in kwargs.items():
            if key in session_data['progress']:
                session_data['progress'][key] = value
            else:
                session_data[key] = value
        
        session_data['last_updated'] = datetime.now().isoformat()
        
        with open(self.current_session, 'w') as f:
            json.dump(session_data, f, indent=2)
    
    def complete_session(self, password=None):
        """Mark session as complete."""
        if not self.current_session:
            return
        
        self.update_session(
            status='completed' if password else 'failed',
            password=password,
            completed=datetime.now().isoformat()
        )
    
    def list_sessions(self):
        """List all saved sessions."""
        sessions = []
        for filename in os.listdir(self.session_dir):
            if filename.startswith('session_') and filename.endswith('.json'):
                filepath = os.path.join(self.session_dir, filename)
                with open(filepath, 'r') as f:
                    sessions.append(json.load(f))
        
        return sorted(sessions, key=lambda x: x['started'], reverse=True)
    
    def resume_session(self, session_id):
        """Resume a previous session."""
        session_file = os.path.join(self.session_dir, f"session_{session_id}.json")
        
        if not os.path.exists(session_file):
            return None
        
        with open(session_file, 'r') as f:
            session_data = json.load(f)
        
        self.current_session = session_file
        return session_data
