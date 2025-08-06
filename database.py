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
    
    def get_recent_users(self, limit: int = 10) -> List[Dict]:
        """Get recent users with their referral information"""
        users = []
        for user_id, user_data in list(self.data["users"].items())[-limit:]:
            referred_by = user_data.get("referred_by")
            referred_by_id = referred_by if referred_by else "Direct join"
            
            users.append({
                "user_id": user_id,
                "referrals": user_data["referrals"],
                "referred_by": referred_by_id,
                "rewarded": user_data["rewarded"]
            })
        
        return list(reversed(users))  # Most recent first
    
    def get_top_referrers(self, limit: int = 10) -> List[Dict]:
        """Get top referrers sorted by referral count"""
        users_list = []
        for user_id, user_data in self.data["users"].items():
            if user_data["referrals"] > 0:
                users_list.append({
                    "user_id": user_id,
                    "referrals": user_data["referrals"],
                    "rewarded": user_data["rewarded"]
                })
        
        # Sort by referral count descending
        users_list.sort(key=lambda x: x["referrals"], reverse=True)
        return users_list[:limit]
    
    def get_referral_chain(self, user_id: str) -> List[str]:
        """Get the referral chain for a specific user"""
        chain = []
        current_user = str(user_id)
        
        while current_user and current_user in self.data["users"]:
            chain.append(current_user)
            referred_by = self.data["users"][current_user].get("referred_by")
            if referred_by and referred_by != current_user:
                current_user = referred_by
            else:
                break
                
        return chain
    
    def get_statistics(self) -> Dict:
        """Get comprehensive statistics"""
        all_users = self.data["users"]
        total_users = len(all_users)
        
        if total_users == 0:
            return {
                "total_users": 0,
                "rewarded_users": 0,
                "total_referrals": 0,
                "success_rate": 0,
                "avg_referrals": 0,
                "referred_users": 0,
                "direct_joins": 0
            }
        
        rewarded_users = sum(1 for user_data in all_users.values() if user_data["rewarded"])
        total_referrals = sum(user_data["referrals"] for user_data in all_users.values())
        referred_users = sum(1 for user_data in all_users.values() if user_data.get("referred_by"))
        direct_joins = total_users - referred_users
        
        return {
            "total_users": total_users,
            "rewarded_users": rewarded_users,
            "total_referrals": total_referrals,
            "success_rate": (rewarded_users / total_users * 100) if total_users > 0 else 0,
            "avg_referrals": (total_referrals / total_users) if total_users > 0 else 0,
            "referred_users": referred_users,
            "direct_joins": direct_joins
        }

# Global database instance
db = ReferralDatabase()
