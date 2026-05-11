from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Job, Quote
from accounts.models import User
from ratings.models import Rating


# Create your views here.
@login_required
def employer_home(request):
    if request.user.role != 'employer':
        return redirect('worker_home')
    jobs = Job.objects.filter(employer=request.user)
    workers = User.objects.filter(role='worker').prefetch_related('ratings_received')
    for worker in workers:
        worker.ratings = list(worker.ratings_received.all())
        worker.rating_count = len(worker.ratings)
        worker.average_rating = round(sum(r.score for r in worker.ratings) / worker.rating_count, 1) if worker.rating_count else None
        worker.skills_list = [s.strip() for s in worker.skills.split(',') if s.strip()]
    return render(request, 'jobs/employer_home.html', {'jobs': jobs, 'workers': workers})

@login_required
def post_job(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        location = request.POST.get('location', '').strip()
        budget = request.POST.get('budget', '').strip()
        deadline = request.POST.get('deadline')

        if title and description and location and deadline and budget:
            Job.objects.create(
                employer=request.user,
                title=title,
                description=description,
                location=location,
                budget=budget,
                deadline=deadline,
            )
            messages.success(request, 'Job posted successfully.')
        else:
            messages.error(request, 'Please complete all job fields before posting.')
    return redirect('employer_home')

@login_required
def accept_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id, job__employer=request.user)
    if quote.status == 'pending':
        quote.status = 'accepted'
        quote.save()
        job = quote.job
        job.status = 'In Progress'
        job.accepted_quote = quote
        job.winner_worker = quote.worker
        job.final_price = quote.amount
        job.save()
    return redirect('employer_home')

@login_required
def decline_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id, job__employer=request.user)
    if quote.status == 'pending':
        quote.status = 'declined'
        quote.save()
    return redirect('employer_home')
@login_required
def worker_home(request):
    if request.user.role != 'worker':
        return redirect('employer_home')

    if request.method == 'POST' and request.POST.get('profile_action') == 'update_skills':
        new_skill = request.POST.get('new_skill', '').strip()
        if new_skill:
            existing_skills = [s.strip() for s in request.user.skills.split(',') if s.strip()]
            if new_skill.lower() not in [s.lower() for s in existing_skills]:
                existing_skills.append(new_skill)
                request.user.skills = ', '.join(existing_skills)
                request.user.save()
                messages.success(request, f'Added skill: {new_skill}')
            else:
                messages.info(request, f'You already have the skill "{new_skill}".')
        else:
            messages.error(request, 'Please enter a skill before saving.')
        return redirect('worker_home')

    user_skills = [s.strip() for s in request.user.skills.split(',') if s.strip()]
    all_jobs = Job.objects.filter(status='Pending').exclude(quotes__worker=request.user)
    matching_jobs = all_jobs
    if user_skills:
        matching_jobs = all_jobs.filter(title__icontains=user_skills[0])
    pending_quotes = Quote.objects.filter(worker=request.user, status='pending')
    accepted_jobs = Job.objects.filter(winner_worker=request.user, status='In Progress')
    completed_jobs = Job.objects.filter(winner_worker=request.user, status='Completed')
    return render(request, 'jobs/worker_home.html', {
        'all_jobs': all_jobs,
        'matching_jobs': matching_jobs,
        'pending_quotes': pending_quotes,
        'accepted_jobs': accepted_jobs,
        'completed_jobs': completed_jobs,
        'user_skills': user_skills,
    })

@login_required
def send_quote(request, job_id):
    job = get_object_or_404(Job, id=job_id, status='Pending')
    if request.method == 'POST':
        amount = request.POST.get('amount')
        message = request.POST.get('message', '')
        Quote.objects.create(job=job, worker=request.user, amount=amount, message=message)
    return redirect('worker_home')

@login_required
def cancel_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id, worker=request.user, status='pending')
    quote.status = 'cancelled'
    quote.save()
    return redirect('worker_home')

@login_required
def mark_job_complete(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user, status='In Progress')
    job.status = 'Completed'
    job.save()
    messages.success(request, 'Job marked as completed.')
    return redirect('employer_home')

@login_required
def mark_worker_complete(request, job_id):
    job = get_object_or_404(Job, id=job_id, winner_worker=request.user, status='In Progress')
    job.status = 'Completed'
    job.save()
    messages.success(request, 'Job marked as completed.')
    return redirect('worker_home')

@login_required
def rate_worker(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user, status='Completed', winner_worker__isnull=False)
    if request.method == 'POST':
        score = request.POST.get('score')
        comment = request.POST.get('comment', '')
        try:
            score = int(score)
        except (TypeError, ValueError):
            score = None

        if score and 1 <= score <= 5:
            Rating.objects.create(
                from_user=request.user,
                to_user=job.winner_worker,
                job=job,
                score=score,
                comment=comment,
            )
            messages.success(request, 'Worker rated successfully.')
            return redirect('employer_home')
        messages.error(request, 'Enter a rating from 1 to 5.')

    return render(request, 'jobs/rate_worker.html', {'job': job})