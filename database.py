import json
import os
from typing import Dict, List, Optional
from config import DATABASE_FILE

class ReferralDatabase:
    def __init__(self):
        self.data = self.load_data()
    
    def load_data(self) -> Dict:
        """Load data from JSON file or create empty structure"""
        if os.path.exists(DATABASE_FILE):
            try:
                with open(DATABASE_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        # Return empty structure if file doesn't exist or is corrupted
        return {
            "users": {},  # user_id -> {referrals: int, referred_by: user_id, rewarded: bool}
            "referral_relationships": {}  # referred_user_id -> referrer_user_id
        }
    
    def save_data(self):
        """Save data to JSON file"""
        try:
            with open(DATABASE_FILE, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def clear_database(self):
        """Clear all data and reinitialize"""
        self.data = {
            "users": {},
            "referral_relationships": {}
        }
        self.save_data()
        print("Database cleared successfully!")
    
    def add_user(self, user_id: str, referred_by: Optional[str] = None) -> bool:
        """
        Add a new user to the database
        Returns True if user was added successfully, False if already exists
        """
        user_id = str(user_id)
        
        # Check if user already exists
        if user_id in self.data["users"]:
            return False
        
        # Validate referrer exists and prevent self-referral
        if referred_by:
            referred_by = str(referred_by)
            if referred_by == user_id:
                return False  # Self-referral not allowed
            
            if referred_by not in self.data["users"]:
                return False  # Referrer doesn't exist
        
        # Add user
        self.data["users"][user_id] = {
            "referrals": 0,
            "referred_by": referred_by,
            "rewarded": False
        }
        
        # Track referral relationship
        if referred_by:
            self.data["referral_relationships"][user_id] = referred_by
            # Increment referrer's count
            self.data["users"][referred_by]["referrals"] += 1
        
        self.save_data()
        return True
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user data"""
        return self.data["users"].get(str(user_id))
    
    def get_referral_count(self, user_id: str) -> int:
        """Get number of successful referrals for a user"""
        user = self.get_user(str(user_id))
        return user["referrals"] if user else 0
    
    def is_user_rewarded(self, user_id: str) -> bool:
        """Check if user has already been rewarded"""
        user = self.get_user(str(user_id))
        return user["rewarded"] if user else False
    
    def mark_user_rewarded(self, user_id: str):
        """Mark user as rewarded"""
        user_id = str(user_id)
        if user_id in self.data["users"]:
            self.data["users"][user_id]["rewarded"] = True
            self.save_data()
    
    def user_exists(self, user_id: str) -> bool:
        """Check if user exists in database"""
        return str(user_id) in self.data["users"]
    
    def get_referrer(self, user_id: str) -> Optional[str]:
        """Get who referred this user"""
        return self.data["referral_relationships"].get(str(user_id))
    
    def get_all_users(self) -> Dict:
        """Get all users data (for admin purposes)"""
        return self.data["users"]

# Global database instance
db = ReferralDatabase()
