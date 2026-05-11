from django.urls import path
from . import views

urlpatterns = [
    path('employer/', views.employer_home, name='employer_home'),
    path('worker/', views.worker_home, name='worker_home'),
    path('post-job/', views.post_job, name='post_job'),
    path('accept-quote/<int:quote_id>/', views.accept_quote, name='accept_quote'),
    path('decline-quote/<int:quote_id>/', views.decline_quote, name='decline_quote'),
    path('send-quote/<int:job_id>/', views.send_quote, name='send_quote'),
    path('cancel-quote/<int:quote_id>/', views.cancel_quote, name='cancel_quote'),
    path('mark-job-complete/<int:job_id>/', views.mark_job_complete, name='mark_job_complete'),
    path('mark-worker-complete/<int:job_id>/', views.mark_worker_complete, name='mark_worker_complete'),
    path('rate-worker/<int:job_id>/', views.rate_worker, name='rate_worker'),
]