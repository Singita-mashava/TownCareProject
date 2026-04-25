from django.shortcuts import render
from django.contrib import messages
from report.storage import IssueStorage

def track_issue(request):
    """Track an issue by reference number - no login required"""
    issue = None
    reference_number = None
    
    if request.method == 'POST':
        reference_number = request.POST.get('reference_number', '').strip().upper()
        issue = IssueStorage.get_issue(reference_number)
        if not issue:
            messages.error(request, '❌ No issue found with that reference number. Please check and try again.')
    
    context = {
        'issue': issue,
        'reference_number': reference_number,
    }
    return render(request, 'track/track_issue.html', context)
