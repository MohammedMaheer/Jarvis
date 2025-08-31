import json
import os
from datetime import datetime
from typing import Dict, List, Any

class UserPersonalization:
    def __init__(self, user_profile_file: str = "user_profile.json"):
        """Initialize user personalization system"""
        self.profile_file = user_profile_file
        self.profile = self.load_profile()
        
    def load_profile(self) -> Dict[str, Any]:
        """Load user profile from file"""
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Default profile
        return {
            "name": "User",
            "preferences": {
                "weather_location": "Bengaluru",
                "news_categories": ["technology", "science"],
                "music_genre": "hip-hop",
                "wake_up_time": "07:00",
                "sleep_time": "23:00"
            },
            "interests": [],
            "conversation_history": [],
            "learning_data": {},
            "last_updated": datetime.now().isoformat()
        }
    
    def save_profile(self):
        """Save user profile to file"""
        self.profile["last_updated"] = datetime.now().isoformat()
        try:
            with open(self.profile_file, 'w') as f:
                json.dump(self.profile, f, indent=2)
        except Exception as e:
            print(f"Error saving profile: {e}")
    
    def get_user_name(self) -> str:
        """Get user's name"""
        return self.profile.get("name", "User")
    
    def set_user_name(self, name: str):
        """Set user's name"""
        self.profile["name"] = name
        self.save_profile()
    
    def get_preference(self, key: str) -> Any:
        """Get a user preference"""
        return self.profile.get("preferences", {}).get(key)
    
    def set_preference(self, key: str, value: Any):
        """Set a user preference"""
        if "preferences" not in self.profile:
            self.profile["preferences"] = {}
        self.profile["preferences"][key] = value
        self.save_profile()
    
    def add_interest(self, interest: str):
        """Add user interest"""
        if "interests" not in self.profile:
            self.profile["interests"] = []
        if interest not in self.profile["interests"]:
            self.profile["interests"].append(interest)
            self.save_profile()
    
    def get_interests(self) -> List[str]:
        """Get user interests"""
        return self.profile.get("interests", [])
    
    def get_conversation_history(self, limit: int = 20) -> List[Dict[str, str]]:
        """Get recent conversation history for context tracking"""
        history = self.profile.get("conversation_history", [])
        return history[-limit:] if limit else history

    def add_to_history(self, query: str, response: str):
        """Add conversation to history and save"""
        if "conversation_history" not in self.profile:
            self.profile["conversation_history"] = []
        self.profile["conversation_history"].append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "response": response
        })
        # Limit history size for performance
        if len(self.profile["conversation_history"]) > 100:
            self.profile["conversation_history"] = self.profile["conversation_history"][-100:]
        self.save_profile()
    
    def learn_from_interaction(self, context: str, user_feedback: str):
        """Learn from user interaction"""
        if "learning_data" not in self.profile:
            self.profile["learning_data"] = {}
        
        if context not in self.profile["learning_data"]:
            self.profile["learning_data"][context] = []
        
        self.profile["learning_data"][context].append({
            "timestamp": datetime.now().isoformat(),
            "feedback": user_feedback
        })
        
        self.save_profile()
    
    def request_feedback(self, query: str, response: str, timeout: int = 5):
        """Prompt user for feedback after an interaction and learn from it, with timeout"""
        import sys
        import select
        print(f"Did you find this response helpful? (yes/no)")
        print(f"(Auto-continue in {timeout} seconds if no response)")
        feedback = None
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if ready:
            feedback = sys.stdin.readline().strip().lower()
        else:
            print("No feedback received. Continuing...")
            feedback = 'no_response'
        self.learn_from_interaction(query, feedback)
        if feedback == 'yes':
            print("Great! I'll keep improving.")
        elif feedback == 'no':
            print("Thanks for your feedback. I'll try to do better next time.")
        else:
            print("Feedback skipped.")
    
    def get_context_for_ai(self) -> str:
        """Get user context for AI personalization"""
        context_parts = []
        
        # Add user name
        context_parts.append(f"User's name: {self.get_user_name()}")
        
        # Add preferences
        prefs = self.profile.get("preferences", {})
        if prefs:
            context_parts.append("User preferences:")
            for key, value in prefs.items():
                context_parts.append(f"- {key}: {value}")
        
        # Add interests
        interests = self.get_interests()
        if interests:
            context_parts.append(f"User interests: {', '.join(interests)}")
        
        # Add recent conversation context
        history = self.profile.get("conversation_history", [])
        if history:
            recent = history[-3:]  # Last 3 conversations
            context_parts.append("Recent conversation context:")
            for conv in recent:
                context_parts.append(f"- Q: {conv['query'][:50]}...")
        
        return "\n".join(context_parts)
    
    def get_time_based_greeting(self) -> str:
        """Get personalized greeting based on time"""
        current_hour = datetime.now().hour
        name = self.get_user_name()
        
        if 5 <= current_hour < 12:
            return f"Good morning, {name}!"
        elif 12 <= current_hour < 17:
            return f"Good afternoon, {name}!"
        elif 17 <= current_hour < 21:
            return f"Good evening, {name}!"
        else:
            return f"Hello, {name}!"
    
    def get_profile(self) -> Dict[str, Any]:
        """Get the complete user profile"""
        return self.profile.copy()

# Test function
if __name__ == "__main__":
    # Test personalization
    user = UserPersonalization()
    print(f"User name: {user.get_user_name()}")
    print(f"Context: {user.get_context_for_ai()}")
    print(f"Greeting: {user.get_time_based_greeting()}")
