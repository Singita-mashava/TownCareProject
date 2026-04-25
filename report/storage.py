import json
import os
from datetime import datetime
import random
import string
from django.conf import settings

class IssueStorage:
    """Handle storage of issues in JSON file"""
    
    DATA_FILE = os.path.join(settings.BASE_DIR, 'data', 'issues.json')
    
    @classmethod
    def _ensure_data_dir(cls):
        """Ensure data directory exists"""
        os.makedirs(os.path.dirname(cls.DATA_FILE), exist_ok=True)
    
    @classmethod
    def _load_data(cls):
        """Load issues from JSON file"""
        cls._ensure_data_dir()
        if os.path.exists(cls.DATA_FILE):
            with open(cls.DATA_FILE, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except:
                    return {}
        return {}
    
    @classmethod
    def _save_data(cls, data):
        """Save issues to JSON file"""
        cls._ensure_data_dir()
        with open(cls.DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def create_issue(cls, issue_data):
        """Create a new issue"""
        data = cls._load_data()
        
        # Generate reference number
        year = datetime.now().strftime('%Y')
        month = datetime.now().strftime('%m')
        day = datetime.now().strftime('%d')
        random_digits = ''.join(random.choices(string.digits, k=6))
        reference_number = f"TWN-{year}{month}{day}-{random_digits}"
        
        # Create issue record
        issue = {
            'reference_number': reference_number,
            'title': issue_data.get('title'),
            'description': issue_data.get('description'),
            'category': issue_data.get('category'),
            'category_name': issue_data.get('category_name'),
            'latitude': issue_data.get('latitude'),
            'longitude': issue_data.get('longitude'),
            'address': issue_data.get('address'),
            'priority': issue_data.get('priority', 'medium'),
            'contact_name': issue_data.get('contact_name', ''),
            'contact_email': issue_data.get('contact_email', ''),
            'contact_phone': issue_data.get('contact_phone', ''),
            'image': issue_data.get('image'),
            'voice_recording': issue_data.get('voice_recording'),
            'status': 'pending',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'updates': [],
            'comments': []
        }
        
        data[reference_number] = issue
        cls._save_data(data)
        return reference_number
    
    @classmethod
    def get_issue(cls, reference_number):
        """Get issue by reference number"""
        data = cls._load_data()
        return data.get(reference_number)
    
    @classmethod
    def update_issue_status(cls, reference_number, status):
        """Update issue status"""
        data = cls._load_data()
        if reference_number in data:
            old_status = data[reference_number]['status']
            data[reference_number]['status'] = status
            data[reference_number]['updated_at'] = datetime.now().isoformat()
            
            data[reference_number]['updates'].append({
                'date': datetime.now().isoformat(),
                'old_status': old_status,
                'new_status': status,
                'message': f'Status changed from {old_status} to {status}'
            })
            
            cls._save_data(data)
            return True
        return False
    
    @classmethod
    def add_comment(cls, reference_number, commenter_name, comment):
        """Add comment to issue"""
        data = cls._load_data()
        if reference_number in data:
            data[reference_number]['comments'].append({
                'commenter_name': commenter_name,
                'comment': comment,
                'created_at': datetime.now().isoformat()
            })
            data[reference_number]['updated_at'] = datetime.now().isoformat()
            cls._save_data(data)
            return True
        return False
    
    @classmethod
    def get_all_issues(cls, limit=10):
        """Get all issues (for admin/stats)"""
        data = cls._load_data()
        issues = list(data.values())
        issues.sort(key=lambda x: x['created_at'], reverse=True)
        return issues[:limit]
    
    @classmethod
    def get_statistics(cls):
        """Get platform statistics"""
        data = cls._load_data()
        issues = list(data.values())
        
        total = len(issues)
        active = sum(1 for i in issues if i['status'] in ['pending', 'in_progress'])
        resolved = sum(1 for i in issues if i['status'] == 'resolved')
        
        return {
            'total': total,
            'active': active,
            'resolved': resolved,
        }

class CategoryStorage:
    """Handle storage of categories in JSON file"""
    
    DATA_FILE = os.path.join(settings.BASE_DIR, 'data', 'categories.json')
    
    @classmethod
    def _ensure_data_dir(cls):
        os.makedirs(os.path.dirname(cls.DATA_FILE), exist_ok=True)
    
    @classmethod
    def _load_data(cls):
        cls._ensure_data_dir()
        if os.path.exists(cls.DATA_FILE):
            with open(cls.DATA_FILE, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except:
                    return cls._get_default_categories()
        return cls._get_default_categories()
    
    @classmethod
    def _save_data(cls, data):
        cls._ensure_data_dir()
        with open(cls.DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def _get_default_categories(cls):
        """Return default categories"""
        return [
            {'id': 1, 'name': 'Potholes & Road Damage', 'icon': 'fas fa-road', 'description': 'Report potholes, sinkholes, or damaged road surfaces'},
            {'id': 2, 'name': 'Street Lighting', 'icon': 'fas fa-lightbulb', 'description': 'Report broken or malfunctioning street lights'},
            {'id': 3, 'name': 'Water Leaks', 'icon': 'fas fa-tint', 'description': 'Report water leaks, burst pipes, or water pressure issues'},
            {'id': 4, 'name': 'Sewage Issues', 'icon': 'fas fa-poop', 'description': 'Report blocked drains, sewage spills, or foul odors'},
            {'id': 5, 'name': 'Waste Collection', 'icon': 'fas fa-trash-alt', 'description': 'Report missed trash collection or illegal dumping'},
            {'id': 6, 'name': 'Electricity Outage', 'icon': 'fas fa-bolt', 'description': 'Report power outages or electrical faults'},
            {'id': 7, 'name': 'Parks Maintenance', 'icon': 'fas fa-tree', 'description': 'Report issues in public parks and recreational areas'},
            {'id': 8, 'name': 'Noise Complaints', 'icon': 'fas fa-volume-up', 'description': 'Report excessive noise disturbances'},
            {'id': 9, 'name': 'Graffiti', 'icon': 'fas fa-paint-brush', 'description': 'Report graffiti on public property'},
            {'id': 10, 'name': 'Sidewalk Issues', 'icon': 'fas fa-walking', 'description': 'Report damaged or blocked sidewalks'},
        ]
    
    @classmethod
    def get_all_categories(cls):
        return cls._load_data()
    
    @classmethod
    def get_category(cls, category_id):
        categories = cls._load_data()
        for cat in categories:
            if cat['id'] == int(category_id):
                return cat
        return None