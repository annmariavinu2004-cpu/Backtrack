# main/urls.py

from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [

    # ===========================
    # Authentication URLs
    # ===========================
    path('register/', views.register_view, name='register'),
    path('login/', views.custom_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # ===========================
    # Password Reset URLs
    # ===========================
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='main/password_reset.html'), 
         name='password_reset'),
    
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(template_name='main/password_reset_done.html'), 
         name='password_reset_done'),
    
    path('password-reset-confirm/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(template_name='main/password_reset_confirm.html'), 
         name='password_reset_confirm'),
    
    path('password-reset-complete/', 
         auth_views.PasswordResetCompleteView.as_view(template_name='main/password_reset_complete.html'), 
         name='password_reset_complete'),

    # ===========================
    # Main Pages
    # ===========================
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('terms/', views.terms, name='terms'),

    # ===========================
    # Profile & Dashboard
    # ===========================
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/<str:username>/', views.public_profile, name='public_profile'),
    path('reset-password/', views.simple_password_reset, name='simple_password_reset'),

    # ===========================
    # Lost & Found Items
    # ===========================
    path('add/', views.add_item, name='add_item'),
    path('browse/', views.browse_items, name='browse_items'),
    path('item/<int:item_id>/', views.item_detail_view, name='item_detail'),
    path('item/<int:item_id>/contact/', views.contact_user, name='contact_user'),
    path('item/<int:item_id>/messages/', views.item_messages, name='item_messages'),
    path('delete/<int:item_id>/', views.delete_item, name='delete_item'),
    path('item/<int:item_id>/mark-found/', views.mark_item_found, name='mark_item_found'),

    # ===========================
    # Messaging System
    # ===========================
    path('inbox/', views.inbox, name='inbox'),
    path('inbox/<int:item_id>/', views.inbox, name='inbox'),
    path('reply/<int:message_id>/', views.reply_message, name='reply_message'),

    # ===========================
    # Admin
    # ===========================

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin_users/', views.admin_users, name='admin_users'),
    path('admin_posts/', views.admin_posts, name='admin_posts'),
    path('admin_edit_user/<int:user_id>', views.admin_edit_user, name='admin_edit_user'),
    path('admin_delete_user/<int:user_id>', views.admin_delete_user, name='admin_delete_user'),
    path('admin_edit_post/<int:item_id>/', views.admin_edit_post, name='admin_edit_post'),
    path('admin_delete_post/<int:item_id>', views.admin_delete_post, name='admin_delete_post'),
]


# ===========================
# Media Configuration
# ===========================
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
