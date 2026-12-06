import os

from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.db import connection


def health_check(request):
    """Lightweight health check for Vercel / uptime monitors."""
    db_ok = True
    db_error = ''
    try:
        connection.ensure_connection()
    except Exception as exc:
        db_ok = False
        db_error = str(exc)[:200]
    status_code = 200 if db_ok else 503
    return JsonResponse(
        {'status': 'ok' if db_ok else 'degraded', 'database': db_ok, 'detail': db_error},
        status=status_code,
    )
from learning import micro_views, seo_views
from learning.boss_views import boss_page
from learning.session_views import equations_page, map_page, practicals_page, today_page
from learning.my_cards_views import my_cards_page
from learning.marking_views import written_page
from learning.game_views import game_play_page, games_hub_page
from learning.views import frontend_view, lessons_page, quiz_page, parent_dashboard_page, revision_planner_page, mock_tests_page, subjects_page, flashcards_page, mistakes_page, mistake_retry_page, exam_readiness_page, subject_detail_page
from learning.billing_views import (
    create_checkout_session,
    stripe_webhook,
    billing_status,
    billing_success_page,
    billing_cancel_page,
)
from users import views as user_views

urlpatterns = [
    path('api/health/', health_check, name='health_check'),
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),  # User authentication API endpoints
    path('api/billing/create-checkout-session/', create_checkout_session, name='billing-create-checkout'),
    path('api/billing/webhook/', stripe_webhook, name='billing-webhook'),
    path('api/billing/status/', billing_status, name='billing-status'),
    path('billing/success/', billing_success_page, name='billing-success'),
    path('billing/cancel/', billing_cancel_page, name='billing-cancel'),
    path('api/', include('learning.urls')),  # Learning API endpoints
    path('login/', user_views.login_page, name='login_page'),  # Login page
    path('register/', user_views.register_page, name='register_page'),  # Register page
    path('forgot-password/', user_views.forgot_password_page, name='forgot_password_page'),
    path('reset-password/', user_views.reset_password_page, name='reset_password_page'),
    path('settings/', user_views.settings_page, name='settings_page'),
    path('onboarding/exam-dates/', user_views.onboarding_exam_dates_page, name='onboarding_exam_dates_page'),
    path('lessons/', lessons_page, name='lessons_page'),
    path('learn/<int:lesson_id>/', micro_views.micro_lesson_page, name='micro_lesson_page'),
    path('quiz/', quiz_page, name='quiz_page'),
    path('boss/<int:topic_id>/', boss_page, name='boss_page'),
    path('games/', games_hub_page, name='games_hub_page'),
    path('games/<slug:slug>/', game_play_page, name='game_play_page'),
    path('subjects/', subjects_page, name='subjects_page'),
    path('subject/<int:subject_id>/', subject_detail_page, name='subject_detail_page'),
    path('practice/<int:subject_id>/', frontend_view, name='practice_subject_page'),
    path('practice/topic/<int:topic_id>/', frontend_view, name='practice_topic_page'),
    path('revision/', revision_planner_page, name='revision_planner_page'),
    path('exam-readiness/', exam_readiness_page, name='exam_readiness_page'),
    path('mock-tests/', mock_tests_page, name='mock_tests_page'),
    path('flashcards/', flashcards_page, name='flashcards_page'),
    path('my-cards/', my_cards_page, name='my_cards_page'),
    path('written/', written_page, name='written_page'),
    path('practicals/', practicals_page, name='practicals_page'),
    path('equations/', equations_page, name='equations_page'),
    path('today/', today_page, name='today_page'),
    path('map/', map_page, name='confidence_map_page'),
    path('mistakes/', mistakes_page, name='mistakes_page'),
    path('mistakes/retry/<int:item_id>/', mistake_retry_page, name='mistake_retry_page'),
    path('parent/<uuid:parent_access_token>/', parent_dashboard_page, name='parent_dashboard_page'),
    path('gcse-maths/', seo_views.subject_page, {'slug': 'gcse-maths'}, name='public_gcse_maths'),
    path('gcse-biology/', seo_views.subject_page, {'slug': 'gcse-biology'}, name='public_gcse_biology'),
    path('gcse-chemistry/', seo_views.subject_page, {'slug': 'gcse-chemistry'}, name='public_gcse_chemistry'),
    path('gcse-physics/', seo_views.subject_page, {'slug': 'gcse-physics'}, name='public_gcse_physics'),
    path('robots.txt', seo_views.robots_txt, name='robots_txt'),
    path('sitemap.xml', seo_views.sitemap_xml, name='sitemap_xml'),
    path('llms.txt', seo_views.llms_txt, name='llms_txt'),
    path('googlecd88e9a3e57f0f7b.html', seo_views.google_verification, name='google_verification'),
    path('', seo_views.home, name='frontend'),  # landing page for visitors, dashboard for students
]

# Local dev only — on Vercel, static files are served from the CDN after collectstatic.
if not os.environ.get('VERCEL'):
    for static_dir in getattr(settings, 'STATICFILES_DIRS', []):
        urlpatterns.append(
            re_path(r'^static/(?P<path>.*)$', serve, {'document_root': static_dir})
        )
    urlpatterns.append(
        re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT})
    )
