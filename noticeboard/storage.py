import json
import os
from datetime import datetime
from django.conf import settings

class NoticeStorage:
    """Handle storage of notices in JSON file"""
    
    DATA_FILE = os.path.join(settings.BASE_DIR, 'data', 'notices.json')
    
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
                    return cls._get_default_notices()
        return cls._get_default_notices()
    
    @classmethod
    def _save_data(cls, data):
        cls._ensure_data_dir()
        with open(cls.DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def _get_default_notices(cls):
        """Return default notices"""
        return [
            {
                'id': 1,
                'title': 'Welcome to TownCare! 🎉',
                'content': 'Welcome to Drakenstein Municipality\'s service delivery platform. Here you can report issues, track progress, and stay informed about municipal services. Together, we can build a better community!',
                'notice_type': 'general',
                'is_urgent': False,
                'is_active': True,
                'location': 'Drakenstein Municipality',
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 2,
                'title': '⚠️ SCHEDULED POWER OUTAGE - Paarl Central',
                'content': 'Eskom has scheduled maintenance on the main substation. Power will be off from 9:00 AM to 3:00 PM on Monday, December 16th. Please plan accordingly and unplug sensitive electronics.',
                'notice_type': 'outage',
                'is_urgent': True,
                'is_active': True,
                'location': 'Paarl Central, Paarl East, Paarl North',
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 3,
                'title': '💧 WATER SUPPLY INTERRUPTION - Wellington',
                'content': 'Emergency repairs on main water pipe due to a burst. Water supply will be interrupted for approximately 4 hours. We apologize for the inconvenience. Tankers will be available at the municipal office.',
                'notice_type': 'water',
                'is_urgent': True,
                'is_active': True,
                'location': 'Wellington Central, Berg River Boulevard',
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 4,
                'title': '🏘️ Community Meeting - Service Delivery Review',
                'content': 'Join us for the quarterly service delivery review meeting at the municipal hall this Saturday at 10:00 AM. All residents are welcome to attend and share their concerns.',
                'notice_type': 'event',
                'is_urgent': False,
                'is_active': True,
                'location': 'Drakenstein Municipal Hall, Main Street',
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 5,
                'title': '🛣️ ROAD CLOSURE - Main Road, Paarl',
                'content': 'Main Road will be closed for repairs from Tuesday to Friday (Dec 17-20). Please use alternative routes: Berg River Boulevard or Lady Grey Street.',
                'notice_type': 'road',
                'is_urgent': False,
                'is_active': True,
                'location': 'Main Road, Paarl',
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 6,
                'title': '🗑️ Waste Collection Schedule - Holiday Season',
                'content': 'During the holiday season, waste collection will operate on an adjusted schedule. Please check our website for your area\'s specific collection days.',
                'notice_type': 'general',
                'is_urgent': False,
                'is_active': True,
                'location': 'All areas',
                'created_at': datetime.now().isoformat()
            },
        ]
    
    @classmethod
    def get_all_notices(cls, limit=None):
        """Get all active notices"""
        data = cls._load_data()
        notices = [n for n in data if n.get('is_active', True)]
        notices.sort(key=lambda x: (x.get('is_urgent', False), x['created_at']), reverse=True)
        if limit:
            return notices[:limit]
        return notices
    
    @classmethod
    def get_notice(cls, notice_id):
        """Get notice by ID"""
        data = cls._load_data()
        for notice in data:
            if notice.get('id') == notice_id:
                return notice
        return None
    
    @classmethod
    def get_urgent_notices(cls):
        """Get urgent notices"""
        data = cls._load_data()
        return [n for n in data if n.get('is_urgent', False) and n.get('is_active', True)]
    
    @classmethod
    def get_type_counts(cls):
        """Get count of notices by type"""
        data = cls._load_data()
        counts = {}
        for notice in data:
            if notice.get('is_active', True):
                notice_type = notice.get('notice_type', 'general')
                counts[notice_type] = counts.get(notice_type, 0) + 1
        return counts