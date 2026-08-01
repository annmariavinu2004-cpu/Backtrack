# main/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db import models
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from django.contrib.auth.models import User


from .forms import (
    LostItemForm,
    RegisterForm,
    EditProfileForm,
    MessageForm,
    ReplyForm,
)
from .models import LostItem, Message, Reply


# ===========================
# General Views
# ===========================

def home(request):
    query = request.GET.get('q')
    if query:
        items = LostItem.objects.filter(
            Q(name__icontains=query) | Q(category__icontains=query)
        ).order_by('-date_reported')
    else:
        items = LostItem.objects.all().order_by('-date_reported')
    return render(request, 'main/home.html', {'items': items})

# ===========================
# Admin Views
# ===========================

def custom_login(request):
    """Custom login view with admin detection"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                auth_login(request, user)
                
                # Check if user is superuser/admin
                if user.is_superuser or user.is_staff:
                    # Redirect to admin transition page
                    return render(request, 'main/admin_login_transition.html', {
                        'username': user.username
                    })
                else:
                    # Regular user - go to home or dashboard
                    messages.success(request, f'Welcome back, {username}!')
                    return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'registration/login.html', {'form': form})

@login_required
def admin_dashboard(request):
    """Admin dashboard - only accessible to superusers"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    # Get statistics
    total_users = User.objects.count()
    total_posts = LostItem.objects.count()
    total_messages = Message.objects.count()
    
    # Get recent users
    recent_users = User.objects.all().order_by('-date_joined')[:10]
    
    # Get recent posts
    recent_posts = LostItem.objects.all().order_by('-date_reported')[:10]
    
    context = {
        'total_users': total_users,
        'total_posts': total_posts,
        'total_messages': total_messages,
        'recent_users': recent_users,
        'recent_posts': recent_posts,
    }
    
    return render(request, 'main/admin_dashboard.html', context)


@login_required
def admin_users(request):
    """Manage all users"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    users = User.objects.all().order_by('-date_joined')
    
    # Add pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'main/admin_users.html', {'page_obj': page_obj})


@login_required
def admin_posts(request):
    """Manage all posts"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')
    
    posts = LostItem.objects.all().order_by('-date_reported')
    
    # Add pagination
    paginator = Paginator(posts, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'main/admin_posts.html', {'page_obj': page_obj})


@login_required
def admin_delete_user(request, user_id):
    """Delete a user"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    user = get_object_or_404(User, id=user_id)
    
    # Prevent deleting yourself
    if user == request.user:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('admin_users')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User "{username}" has been deleted successfully.')
        return redirect('admin_users')
    
    return render(request, 'main/admin_confirm_delete.html', {
        'object': user,
        'object_type': 'user',
        'cancel_url': 'admin_users'
    })


@login_required
def admin_delete_post(request, item_id):
    """Delete a post"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    item = get_object_or_404(LostItem, id=item_id)
    
    if request.method == 'POST':
        item_name = item.name
        item.delete()
        messages.success(request, f'Post "{item_name}" has been deleted successfully.')
        return redirect('admin_posts')
    
    return render(request, 'main/admin_confirm_delete.html', {
        'object': item,
        'object_type': 'post',
        'cancel_url': 'admin_posts'
    })


@login_required
def admin_edit_post(request, item_id):
    """Edit post details"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    item = get_object_or_404(LostItem, id=item_id)
    
    if request.method == 'POST':
        item.name = request.POST.get('name')
        item.category = request.POST.get('category')
        item.description = request.POST.get('description')
        item.status = request.POST.get('status')
        
        # Handle image upload
        if 'image' in request.FILES:
            item.image = request.FILES['image']
        
        item.save()
        messages.success(request, f'Post "{item.name}" has been updated successfully.')
        return redirect('admin_posts')
    
    return render(request, 'main/admin_edit_post.html', {'item': item})


@login_required
def admin_edit_user(request, user_id):
    """Edit user details"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('home')
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        is_active = request.POST.get('is_active') == 'on'
        is_staff = request.POST.get('is_staff') == 'on'
        new_password = request.POST.get('new_password')
        
        user.username = username
        user.email = email
        user.is_active = is_active
        user.is_staff = is_staff
        
        # Change password if provided
        if new_password and new_password.strip():
            user.set_password(new_password)
            messages.success(request, f'Password updated for "{username}".')
        
        user.save()
        
        messages.success(request, f'User "{username}" has been updated successfully.')
        return redirect('admin_users')
    
    return render(request, 'main/admin_edit_user.html', {'user_obj': user})

# ===========================
# General Views
# ===========================

def about(request):
    return render(request, 'main/about.html')


def contact(request):
    return render(request, 'main/contact.html')


def terms(request):
    return render(request, 'main/terms.html')


# ===========================
# Authentication & User Views
# ===========================

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! You can now login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'main/register.html', {'form': form})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Automatically log in after registration
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'main/register.html', {'form': form})


@login_required
def profile_view(request):
    return render(request, 'main/profile.html', {'user': request.user})

from .models import Profile
from .forms import EditProfileForm

@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            user = request.user
            user.username = form.cleaned_data['username']
            user.save()
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        form = EditProfileForm(instance=profile, user=request.user)
    return render(request, 'main/edit_profile.html', {'form': form})


@login_required
def profile(request):
    return render(request, 'main/profile.html')


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import User

def public_profile(request, username):
    user_profile = get_object_or_404(User, username=username)
    return render(request, 'main/public_profile.html', {'user_profile': user_profile})


from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.forms import PasswordChangeForm

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keeps user logged in
            messages.success(request, '✅ Your password has been changed successfully!')
            return redirect('profile')  # redirect anywhere you want
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'main/change_password.html', {'form': form})


# ===========================
# Lost & Found Item Views
# ===========================

@login_required
def add_item(request):
    if request.method == "POST":
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.owner = request.user
            item.save()
            messages.success(request, "Item reported successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "There was an error reporting the item. Please check the form.")
    else:
        form = LostItemForm()
    return render(request, 'main/add_item.html', {'form': form})


@login_required
def dashboard_view(request):
    items = LostItem.objects.filter(owner=request.user)

    # Get messages where user is either sender or recipient
    user_messages = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user)
    ).select_related('item', 'sender', 'recipient').order_by('-timestamp')

    return render(request, 'main/dashboard.html', {
        'items': items,
        'user_messages': user_messages,
    })


@login_required
def item_detail_view(request, item_id):
    item = get_object_or_404(LostItem, id=item_id)
    return render(request, 'main/item_detail.html', {'item': item})


@login_required
def delete_item(request, item_id):
    item = get_object_or_404(LostItem, id=item_id, owner=request.user)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item deleted successfully!')
        return redirect('dashboard')
    messages.error(request, 'Invalid request.')
    return redirect('dashboard')


def browse_items(request):
    items = LostItem.objects.all().order_by('-date_reported')
    return render(request, 'browse_items.html', {'items': items})


# ===========================
# Messaging Views
# ===========================

@login_required
def contact_user(request, item_id):
    item = get_object_or_404(LostItem, id=item_id)

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.recipient = item.owner  # use owner instead of user
            message.item = item
            message.save()
            messages.success(request, 'Message sent successfully!')
            return redirect('item_detail', item_id=item.id)
    else:
        form = MessageForm()

    return render(request, 'main/contact_user.html', {'form': form, 'item': item})


@login_required
def inbox(request):
    # Messages received
    received_messages = Message.objects.filter(
        recipient=request.user
    ).select_related('item', 'sender').order_by('-timestamp')

    # Messages sent
    sent_messages = Message.objects.filter(
        sender=request.user
    ).select_related('item', 'recipient').order_by('-timestamp')

    return render(request, 'main/inbox.html', {
        'received_messages': received_messages,
        'sent_messages': sent_messages,
    })


@login_required
def reply_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content.strip():
            Reply.objects.create(
                message=message,
                sender=request.user,
                content=content
            )
    messages.success(request, 'Reply sent successfully!')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def item_messages(request, item_id):
    item = get_object_or_404(LostItem, id=item_id)

    # Only the item owner should see messages
    if item.owner != request.user:
        return redirect('home')

    item_messages = Message.objects.filter(item=item).order_by('-timestamp')

    # Reply form handling
    if request.method == 'POST':
        reply_form = ReplyForm(request.POST)
        if reply_form.is_valid():
            parent_message_id = request.POST.get('message_id')
            parent_message = get_object_or_404(Message, id=parent_message_id)
            Reply.objects.create(
                message=parent_message,
                sender=request.user,
                content=reply_form.cleaned_data['content']
            )
            return redirect('item_messages', item_id=item.id)
    else:
        reply_form = ReplyForm()

    return render(request, 'main/item_messages.html', {
        'item': item,
        'messages': item_messages,
        'reply_form': reply_form,
    })


def simple_password_reset(request):
    if request.method == "POST":
        username = request.POST.get("username")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('simple_password_reset')

        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            messages.success(request, "Password reset successful! You can now login.")
            return redirect('login')
        except User.DoesNotExist:
            messages.error(request, "No user found with that username.")
            return redirect('simple_password_reset')

    return render(request, "main/simple_password_reset.html")

@login_required
def mark_item_found(request, item_id):
    item = get_object_or_404(LostItem, id=item_id, owner=request.user)
    
    # Only mark recovered if it was originally lost
    if item.status == 'lost':
        item.is_recovered = True
        item.save()
        messages.success(request, f'✅ Your lost item "{item.name}" has been marked as recovered!')
    return redirect('item_detail', item_id=item.id)


