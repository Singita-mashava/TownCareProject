from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import os
from datetime import datetime
from django.conf import settings
from .storage import IssueStorage, CategoryStorage
from noticeboard.storage import NoticeStorage

def home(request):
    """Complete home page with statistics and instructions"""
    recent_issues = IssueStorage.get_all_issues(limit=6)
    stats = IssueStorage.get_statistics()
    recent_notices = NoticeStorage.get_all_notices(limit=5)
    urgent_notices = NoticeStorage.get_urgent_notices()
    
    context = {
        'recent_issues': recent_issues,
        'active_issues': stats['active'],
        'resolved_issues': stats['resolved'],
        'total_issues': stats['total'],
        'recent_notices': recent_notices,
        'urgent_notices': urgent_notices,
    }
    return render(request, 'home.html', context)

def about(request):
    """About page"""
    stats = IssueStorage.get_statistics()
    context = {
        'total_issues': stats['total'],
        'resolved_issues': stats['resolved'],
    }
    return render(request, 'about.html', context)

def contact(request):
    """Contact page"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Save contact message to file
        contact_data = {
            'name': name,
            'email': email,
            'subject': subject,
            'message': message,
            'date': datetime.now().isoformat()
        }
        
        import json
        contacts_file = os.path.join(settings.BASE_DIR, 'data', 'contacts.json')
        
        if os.path.exists(contacts_file):
            with open(contacts_file, 'r', encoding='utf-8') as f:
                contacts = json.load(f)
        else:
            contacts = []
        
        contacts.append(contact_data)
        
        with open(contacts_file, 'w', encoding='utf-8') as f:
            json.dump(contacts, f, indent=2, ensure_ascii=False)
        
        messages.success(request, 'Thank you for your message! We will respond within 48 hours.')
        return redirect('contact')
    return render(request, 'contact.html')

def report_issue(request):
    """Report a new issue - no login required"""
    categories = CategoryStorage.get_all_categories()
    
    if request.method == 'POST':
        category_id = request.POST.get('category')
        category = CategoryStorage.get_category(category_id) if category_id else None
        
        title = request.POST.get('title')
        description = request.POST.get('description')
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')
        address = request.POST.get('address')
        priority = request.POST.get('priority', 'medium')
        contact_name = request.POST.get('contact_name', '')
        contact_email = request.POST.get('contact_email', '')
        contact_phone = request.POST.get('contact_phone', '')
        
        # Handle image upload
        image_path = None
        if request.FILES.get('image'):
            image_file = request.FILES['image']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"issue_{timestamp}.jpg"
            file_path = os.path.join('issues', filename)
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            with open(full_path, 'wb+') as destination:
                for chunk in image_file.chunks():
                    destination.write(chunk)
            image_path = file_path
        
        # Handle voice recording
        voice_path = None
        if request.FILES.get('voice_recording'):
            voice_file = request.FILES['voice_recording']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"voice_{timestamp}.webm"
            file_path = os.path.join('voice_recordings', filename)
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            with open(full_path, 'wb+') as destination:
                for chunk in voice_file.chunks():
                    destination.write(chunk)
            voice_path = file_path
        
        # Create issue
        issue_data = {
            'title': title,
            'description': description,
            'category': category_id,
            'category_name': category['name'] if category else 'Uncategorized',
            'latitude': latitude,
            'longitude': longitude,
            'address': address,
            'priority': priority,
            'contact_name': contact_name,
            'contact_email': contact_email,
            'contact_phone': contact_phone,
            'image': image_path,
            'voice_recording': voice_path,
        }
        
        reference_number = IssueStorage.create_issue(issue_data)
        
        messages.success(request, f'✅ Issue reported successfully! Your reference number is: {reference_number}')
        return redirect('confirmation', reference_number=reference_number)
    
    context = {
        'categories': categories,
    }
    return render(request, 'report/report_issue.html', context)

def confirmation(request, reference_number):
    """Confirmation page"""
    issue = IssueStorage.get_issue(reference_number)
    if not issue:
        messages.error(request, 'Issue not found')
        return redirect('home')
    return render(request, 'report/confirmation.html', {'issue': issue})

def issue_detail(request, reference_number):
    """View issue details and comments"""
    issue = IssueStorage.get_issue(reference_number)
    if not issue:
        messages.error(request, 'Issue not found')
        return redirect('track_issue')
    
    if request.method == 'POST' and 'comment' in request.POST:
        comment_text = request.POST.get('comment')
        commenter_name = request.POST.get('commenter_name', 'Anonymous Resident')
        if comment_text:
            IssueStorage.add_comment(reference_number, commenter_name, comment_text)
            messages.success(request, 'Comment added successfully!')
            return redirect('issue_detail', reference_number=reference_number)
    
    context = {
        'issue': issue,
        'comments': issue.get('comments', []),
    }
    return render(request, 'report/issue_detail.html', context)

@csrf_exempt
@require_http_methods(["POST"])
def save_voice_recording(request):
    """Save voice recording from browser"""
    try:
        if request.FILES.get('audio'):
            audio_file = request.FILES['audio']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"voice_{timestamp}.webm"
            
            file_path = os.path.join(settings.MEDIA_ROOT, 'voice_recordings', filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'wb+') as destination:
                for chunk in audio_file.chunks():
                    destination.write(chunk)
            
            return JsonResponse({'success': True, 'filename': f'voice_recordings/{filename}'})
        return JsonResponse({'success': False, 'error': 'No audio file received'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})