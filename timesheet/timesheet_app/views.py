import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Project, TimesheetEntry, UserProfile


def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': 'employee'})
    return profile


@login_required
def dashboard(request):
    profile = get_or_create_profile(request.user)
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    # Weekly hours
    weekly_entries = TimesheetEntry.objects.filter(
        user=request.user, date__range=[week_start, week_end]
    )
    weekly_hours = weekly_entries.aggregate(total=Sum('hours'))['total'] or 0

    # Monthly hours
    monthly_entries = TimesheetEntry.objects.filter(
        user=request.user, date__year=today.year, date__month=today.month
    )
    monthly_hours = monthly_entries.aggregate(total=Sum('hours'))['total'] or 0

    # Pending submissions
    pending_count = TimesheetEntry.objects.filter(
        user=request.user, status='draft'
    ).count()

    # Recent entries
    recent_entries = TimesheetEntry.objects.filter(
        user=request.user
    ).select_related('project').order_by('-date')[:8]

    # Manager: pending approvals
    pending_approvals = 0
    if profile.is_manager_or_admin:
        pending_approvals = TimesheetEntry.objects.filter(status='submitted').count()

    # Weekly chart data (last 7 days)
    chart_labels = []
    chart_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        hours = TimesheetEntry.objects.filter(
            user=request.user, date=day
        ).aggregate(total=Sum('hours'))['total'] or 0
        chart_labels.append(day.strftime('%a'))
        chart_data.append(float(hours))

    context = {
        'profile': profile,
        'weekly_hours': weekly_hours,
        'monthly_hours': monthly_hours,
        'pending_count': pending_count,
        'pending_approvals': pending_approvals,
        'recent_entries': recent_entries,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'today': today.isoformat(),
    }
    return render(request, 'timesheet/dashboard.html', context)


@login_required
def timesheet_list(request):
    profile = get_or_create_profile(request.user)
    entries = TimesheetEntry.objects.filter(user=request.user).select_related('project').order_by('-date')
    projects = Project.objects.filter(is_active=True)
    return render(request, 'timesheet/timesheet_list.html', {
        'entries': entries,
        'projects': projects,
        'profile': profile,
    })


@login_required
@require_http_methods(['POST'])
def entry_create(request):
    try:
        data = json.loads(request.body)
        project = get_object_or_404(Project, id=data['project_id'], is_active=True)
        entry = TimesheetEntry.objects.create(
            user=request.user,
            project=project,
            date=data['date'],
            hours=Decimal(str(data['hours'])),
            description=data['description'],
            status='draft',
        )
        return JsonResponse({'success': True, 'entry': entry_to_dict(entry)})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_http_methods(['PUT'])
def entry_update(request, pk):
    entry = get_object_or_404(TimesheetEntry, pk=pk, user=request.user)
    if entry.status in ('submitted', 'approved'):
        return JsonResponse({'success': False, 'error': 'Cannot edit a submitted or approved entry.'}, status=403)
    try:
        data = json.loads(request.body)
        if 'project_id' in data:
            entry.project = get_object_or_404(Project, id=data['project_id'], is_active=True)
        if 'date' in data:
            entry.date = data['date']
        if 'hours' in data:
            entry.hours = Decimal(str(data['hours']))
        if 'description' in data:
            entry.description = data['description']
        entry.save()
        return JsonResponse({'success': True, 'entry': entry_to_dict(entry)})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_http_methods(['DELETE'])
def entry_delete(request, pk):
    entry = get_object_or_404(TimesheetEntry, pk=pk, user=request.user)
    if entry.status in ('approved',):
        return JsonResponse({'success': False, 'error': 'Cannot delete an approved entry.'}, status=403)
    entry.delete()
    return JsonResponse({'success': True})


@login_required
@require_http_methods(['POST'])
def entry_submit(request, pk):
    entry = get_object_or_404(TimesheetEntry, pk=pk, user=request.user)
    if entry.status != 'draft':
        return JsonResponse({'success': False, 'error': 'Only draft entries can be submitted.'}, status=400)
    entry.status = 'submitted'
    entry.save()
    return JsonResponse({'success': True, 'entry': entry_to_dict(entry)})


@login_required
@require_http_methods(['POST'])
def entry_submit_bulk(request):
    data = json.loads(request.body)
    ids = data.get('ids', [])
    updated = TimesheetEntry.objects.filter(
        id__in=ids, user=request.user, status='draft'
    ).update(status='submitted')
    return JsonResponse({'success': True, 'updated': updated})


@login_required
def approval_list(request):
    profile = get_or_create_profile(request.user)
    if not profile.is_manager_or_admin:
        return redirect('dashboard')
    entries = TimesheetEntry.objects.filter(
        status='submitted'
    ).select_related('user', 'project').order_by('-date')
    return render(request, 'timesheet/approval_list.html', {
        'entries': entries,
        'profile': profile,
    })


@login_required
@require_http_methods(['POST'])
def entry_approve(request, pk):
    profile = get_or_create_profile(request.user)
    if not profile.is_manager_or_admin:
        return JsonResponse({'success': False, 'error': 'Not authorised.'}, status=403)
    entry = get_object_or_404(TimesheetEntry, pk=pk, status='submitted')
    data = json.loads(request.body)
    action = data.get('action')  # 'approve' or 'reject'
    if action == 'approve':
        entry.status = 'approved'
    elif action == 'reject':
        entry.status = 'rejected'
        entry.review_comment = data.get('comment', '')
    else:
        return JsonResponse({'success': False, 'error': 'Invalid action.'}, status=400)
    entry.reviewed_by = request.user
    entry.reviewed_at = timezone.now()
    entry.save()
    return JsonResponse({'success': True, 'entry': entry_to_dict(entry)})


@login_required
def reports(request):
    profile = get_or_create_profile(request.user)
    return render(request, 'timesheet/reports.html', {'profile': profile})


@login_required
def reports_data(request):
    """JSON endpoint for report charts."""
    period = request.GET.get('period', 'month')
    today = date.today()

    if period == 'week':
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
    elif period == 'month':
        start = today.replace(day=1)
        next_month = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
        end = next_month - timedelta(days=1)
    else:  # year
        start = today.replace(month=1, day=1)
        end = today.replace(month=12, day=31)

    qs = TimesheetEntry.objects.filter(user=request.user, date__range=[start, end])

    # By project
    by_project = list(qs.values('project__name', 'project__code').annotate(
        total=Sum('hours')
    ).order_by('-total'))

    # By status
    by_status = list(qs.values('status').annotate(count=Count('id'), hours=Sum('hours')))

    # Daily breakdown
    daily = {}
    for e in qs.values('date', 'hours'):
        d = str(e['date'])
        daily[d] = float(daily.get(d, 0)) + float(e['hours'])

    return JsonResponse({
        'by_project': [{'name': b['project__name'], 'code': b['project__code'], 'hours': float(b['total'])} for b in by_project],
        'by_status': [{'status': b['status'], 'count': b['count'], 'hours': float(b['hours'] or 0)} for b in by_status],
        'daily': [{'date': k, 'hours': v} for k, v in sorted(daily.items())],
        'total_hours': float(qs.aggregate(total=Sum('hours'))['total'] or 0),
        'period': {'start': str(start), 'end': str(end)},
    })


@login_required
def projects_list(request):
    profile = get_or_create_profile(request.user)
    projects = Project.objects.all().annotate(
        total_hours=Sum('entries__hours'),
        entry_count=Count('entries')
    )
    return render(request, 'timesheet/projects.html', {
        'projects': projects,
        'profile': profile,
    })


@login_required
@require_http_methods(['POST'])
def project_create(request):
    profile = get_or_create_profile(request.user)
    if not profile.is_manager_or_admin:
        return JsonResponse({'success': False, 'error': 'Not authorised.'}, status=403)
    data = json.loads(request.body)
    project = Project.objects.create(
        name=data['name'],
        code=data['code'].upper(),
        description=data.get('description', ''),
        client=data.get('client', ''),
        created_by=request.user,
    )
    return JsonResponse({'success': True, 'project': {
        'id': project.id, 'name': project.name,
        'code': project.code, 'client': project.client,
    }})


@login_required
@require_http_methods(['POST'])
def project_toggle(request, pk):
    profile = get_or_create_profile(request.user)
    if not profile.is_manager_or_admin:
        return JsonResponse({'success': False, 'error': 'Not authorised.'}, status=403)
    project = get_object_or_404(Project, pk=pk)
    project.is_active = not project.is_active
    project.save()
    return JsonResponse({'success': True, 'is_active': project.is_active})


@login_required
def api_projects(request):
    projects = list(Project.objects.filter(is_active=True).values('id', 'name', 'code', 'client'))
    return JsonResponse({'projects': projects})


@login_required
def api_entries(request):
    entries = TimesheetEntry.objects.filter(user=request.user).select_related('project').order_by('-date')
    return JsonResponse({'entries': [entry_to_dict(e) for e in entries]})


def entry_to_dict(e):
    return {
        'id': e.id,
        'project_id': e.project_id,
        'project_name': e.project.name,
        'project_code': e.project.code,
        'date': str(e.date),
        'hours': float(e.hours),
        'description': e.description,
        'status': e.status,
        'created_at': e.created_at.isoformat(),
    }
