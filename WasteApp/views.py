from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from .forms import LoginForm, RegisterForm, WasteRequestForm, AdminScheduleForm
from .models import UserProfile, WasteRequest, Worker
        

def check_username_availability(request):
    """AJAX view to check if username is available"""
    if request.method == 'GET' and 'username' in request.GET:
        username = request.GET['username'].strip()
        if len(username) < 3:
            return JsonResponse({'available': False, 'message': 'Username must be at least 3 characters'})
        
        is_available = not User.objects.filter(username__iexact=username).exists()
        message = 'Username is available' if is_available else 'Username is already taken'
        
        return JsonResponse({'available': is_available, 'message': message})
    
    return JsonResponse({'available': False, 'message': 'Invalid request'})

def view_register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            # Create user profile
            UserProfile.objects.create(
                user=user,
                phone_number=form.cleaned_data['phone_number']
            )
            # Automatically log in the user after registration
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Smart Waste Tracker!')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

def view_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_staff:
                    return redirect('admin_dashboard')
                else:
                    return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def view_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

def view_home(request):
    return render(request, 'home.html')

@login_required
def dashboard(request):
    """Resident dashboard to view and submit waste requests"""
    # Ensure user is properly authenticated
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.method == 'POST':
        form = WasteRequestForm(request.POST, request.FILES)
        if form.is_valid():
            waste_request = form.save(commit=False)
            waste_request.user = request.user
            waste_request.save()
            messages.success(request, 'Your waste pickup request has been submitted!')
            return redirect('dashboard')
    else:
        form = WasteRequestForm()
    
    # Fresh query with select_related for efficiency
    user_requests = WasteRequest.objects.filter(user=request.user).select_related('assigned_worker').order_by('-created_at')
    
    context = {
        'form': form, 
        'requests': user_requests,
        'user': request.user  # Explicitly pass user context
    }
    
    response = render(request, 'dashboard.html', context)
    
    # Strong cache control headers to prevent any caching
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    response['Last-Modified'] = timezone.now().strftime('%a, %d %b %Y %H:%M:%S GMT')
    response['ETag'] = ''
    
    return response

def is_admin(user):
    return user.is_staff

@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard to view all requests and manage scheduling"""
    all_requests = WasteRequest.objects.all()
    pending_requests = all_requests.filter(status='pending')
    scheduled_requests = all_requests.filter(status='scheduled')
    completed_requests = all_requests.filter(status='completed')
    
    context = {
        'all_requests': all_requests,
        'pending_requests': pending_requests,
        'scheduled_requests': scheduled_requests,
        'completed_requests': completed_requests,
    }
    return render(request, 'admin_dashboard.html', context)

@user_passes_test(is_admin)
def admin_schedule_request(request, request_id):
    """Admin view to schedule a waste request"""
    waste_request = get_object_or_404(WasteRequest, id=request_id)
    
    if request.method == 'POST':
        form = AdminScheduleForm(request.POST, instance=waste_request)
        if form.is_valid():
            updated_request = form.save()
            if updated_request.status == 'completed' and not updated_request.completed_at:
                updated_request.completed_at = timezone.now()
                updated_request.save()
            messages.success(request, f'Request #{request_id} has been updated!')
            return redirect('admin_dashboard')
    else:
        form = AdminScheduleForm(instance=waste_request)
    
    return render(request, 'admin_schedule.html', {
        'form': form, 
        'waste_request': waste_request
    })