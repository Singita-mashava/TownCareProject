from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.http import Http404
from .storage import NoticeStorage

def noticeboard(request):
    """Display all notices - no login required"""
    notices = NoticeStorage.get_all_notices()
    
    # Filter by type
    notice_type = request.GET.get('type')
    if notice_type:
        notices = [n for n in notices if n.get('notice_type') == notice_type]
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        notices = [n for n in notices if 
                   search_query.lower() in n.get('title', '').lower() or 
                   search_query.lower() in n.get('content', '').lower() or
                   search_query.lower() in n.get('location', '').lower()]
    
    # Pagination
    paginator = Paginator(notices, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    NOTICE_TYPES = [
        ('outage', '⚡ Electricity Outage'),
        ('water', '💧 Water Supply Issue'),
        ('road', '🛣️ Road Closure'),
        ('general', '📢 General Announcement'),
        ('emergency', '🚨 Emergency Alert'),
        ('event', '🎉 Community Event'),
        ('maintenance', '🔧 Scheduled Maintenance'),
    ]
    
    type_counts = NoticeStorage.get_type_counts()
    
    context = {
        'notices': page_obj,
        'notice_types': NOTICE_TYPES,
        'type_counts': type_counts,
        'current_type': notice_type,
        'search_query': search_query,
    }
    return render(request, 'noticeboard/noticeboard.html', context)

def notice_detail(request, notice_id):
    """View a single notice"""
    notice = NoticeStorage.get_notice(notice_id)
    if not notice:
        raise Http404("Notice not found")
    
    all_notices = NoticeStorage.get_all_notices()
    related_notices = [n for n in all_notices if n.get('notice_type') == notice.get('notice_type') and n.get('id') != notice_id][:3]
    
    context = {
        'notice': notice,
        'related_notices': related_notices,
    }
    return render(request, 'noticeboard/notice_detail.html', context)
