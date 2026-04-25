from .storage import NoticeStorage

def noticeboard_processor(request):
    """Add notices to all templates"""
    recent_notices = NoticeStorage.get_all_notices(limit=5)
    urgent_notices = NoticeStorage.get_urgent_notices()[:3]
    return {
        'recent_notices': recent_notices,
        'urgent_notices': urgent_notices,
    }