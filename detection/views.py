

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from django.utils import timezone
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
from .ai_service import analyze_egg_fertility # Import your service
from .models import EggImage
from .forms import EggImageUploadForm
from django.conf import settings
import os

# --- View Functions ---

def home(request):
    """Display the main upload form and handle POST submission with batch counting."""
    # Redirect to login if not authenticated
    if not request.user.is_authenticated:
        return redirect('detection:login')
    
    # Initialize session counters if not exists or if this is a fresh login
    if 'session_total' not in request.session:
        request.session['session_total'] = 0
        request.session['session_fertile'] = 0
        request.session['session_infertile'] = 0
        request.session['session_eggs'] = []
    
    # Handle save batch to history
    if request.method == 'POST' and 'save_batch' in request.POST:
        from .models import AnalysisBatch
        
        if request.session.get('session_total', 0) > 0:
            # Create batch record
            batch = AnalysisBatch.objects.create(
                user=request.user,
                total_eggs=request.session['session_total'],
                fertile_count=request.session['session_fertile'],
                infertile_count=request.session['session_infertile']
            )
            
            # Link eggs to this batch
            egg_ids = request.session.get('session_eggs', [])
            EggImage.objects.filter(id__in=egg_ids).update(batch=batch)
            
            messages.success(request, f'Batch saved! Total: {batch.total_eggs} eggs ({batch.fertile_count} fertile, {batch.infertile_count} infertile)')
            
            # Reset counters
            request.session['session_total'] = 0
            request.session['session_fertile'] = 0
            request.session['session_infertile'] = 0
            request.session['session_eggs'] = []
            
            return redirect('detection:home')
    
    # Handle reset counters
    if request.method == 'POST' and 'reset_counters' in request.POST:
        request.session['session_total'] = 0
        request.session['session_fertile'] = 0
        request.session['session_infertile'] = 0
        request.session['session_eggs'] = []
        messages.info(request, 'Counters reset successfully!')
        return redirect('detection:home')
    
    context = {
        'form': EggImageUploadForm(),
        'result': None,
        'error': None,
        'session_total': request.session.get('session_total', 0),
        'session_fertile': request.session.get('session_fertile', 0),
        'session_infertile': request.session.get('session_infertile', 0),
        'recent_images': EggImage.objects.filter(user=request.user, batch__isnull=True).order_by('-uploaded_at')[:5]
    }
    
    if request.method == 'POST' and 'image' in request.FILES:
        form = EggImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # 1. Save the uploaded image
            egg_image = form.save(commit=False)
            egg_image.user = request.user
            egg_image.save()
            
            # 2. Process the image
            try:
                analysis_result = analyze_egg_fertility(egg_image.image.path)
                
                # 3. Update the egg_image object with results
                egg_image.is_fertile = analysis_result.get('fertile', None)
                egg_image.confidence_score = analysis_result.get('confidence', 0.0) 
                egg_image.detection_notes = analysis_result.get('status', 'Analysis completed')
                egg_image.processed_at = timezone.now()
                egg_image.is_processed = True 
                egg_image.save()
                
                # 4. Update session counters
                request.session['session_total'] = request.session.get('session_total', 0) + 1
                
                if egg_image.is_fertile:
                    request.session['session_fertile'] = request.session.get('session_fertile', 0) + 1
                else:
                    request.session['session_infertile'] = request.session.get('session_infertile', 0) + 1
                
                # Track egg IDs in session
                session_eggs = request.session.get('session_eggs', [])
                session_eggs.append(str(egg_image.id))
                request.session['session_eggs'] = session_eggs
                request.session.modified = True
                
                # Return result to display on same page
                context['result'] = {
                    'fertile': egg_image.is_fertile,
                    'confidence': egg_image.confidence_percentage,
                    'status': egg_image.detection_notes,
                    'image': egg_image
                }
                context['session_total'] = request.session['session_total']
                context['session_fertile'] = request.session['session_fertile']
                context['session_infertile'] = request.session['session_infertile']
                
            except Exception as e:
                # Handle errors during the AI processing step
                context['error'] = f'AI Service Error: {str(e)}'
    
    return render(request, 'detection/home.html', context)

def result(request, image_id):
    """Display analysis results for a specific image."""
    # Redirect to login if not authenticated
    if not request.user.is_authenticated:
        return redirect('detection:login')
    
    egg_image = get_object_or_404(EggImage, id=image_id)
    
    # Calculate overall statistics
    all_images = EggImage.objects.all()
    total_count = all_images.count()
    fertile_count = all_images.filter(is_fertile=True).count()
    non_fertile_count = all_images.filter(is_fertile=False).count()
    
    stats = {
        'total': total_count,
        'fertile': fertile_count,
        'non_fertile': non_fertile_count,
    }
    
    return render(request, 'detection/result.html', {
        'egg_image': egg_image,
        'stats': stats
    })

def history(request):
    """Display history of all analyzed images and batches."""
    # Redirect to login if not authenticated
    if not request.user.is_authenticated:
        return redirect('detection:login')
    
    from .models import AnalysisBatch
    
    # Get user's batches
    batches = AnalysisBatch.objects.filter(user=request.user).order_by('-created_at')
    
    egg_images = EggImage.objects.filter(user=request.user).order_by('-uploaded_at')
    
    # Calculate statistics
    total_count = egg_images.count()
    fertile_count = egg_images.filter(is_fertile=True).count()
    non_fertile_count = egg_images.filter(is_fertile=False).count()
    pending_count = egg_images.filter(is_fertile__isnull=True).count()
    
    context = {
        'batches': batches,
        'egg_images': egg_images,
        'stats': {
            'total': total_count,
            'fertile': fertile_count,
            'non_fertile': non_fertile_count,
            'pending': pending_count,
        }
    }
    return render(request, 'detection/history.html', context)


# --- Authentication Views ---

def signup(request):
    """Handle user registration."""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Validation
        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'detection/signup.html')
        
        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters long!')
            return render(request, 'detection/signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'detection/signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return render(request, 'detection/signup.html')
        
        # Create user
        try:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.save()
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('detection:login')
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            return render(request, 'detection/signup.html')
    
    return render(request, 'detection/signup.html')


def login_view(request):
    """Handle user login."""
    # If already logged in, redirect to home
    if request.user.is_authenticated:
        return redirect('detection:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            auth_login(request, user)
            
            # Reset session counters on login
            request.session['session_total'] = 0
            request.session['session_fertile'] = 0
            request.session['session_infertile'] = 0
            request.session['session_eggs'] = []
            
            messages.success(request, f'Welcome back, {username}!')
            return redirect('detection:home')
        else:
            messages.error(request, 'Invalid username or password!')
            return render(request, 'detection/login.html')
    
    return render(request, 'detection/login.html')


def logout_view(request):
    """Handle user logout."""
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully!')
    return redirect('detection:login')


# --- Internal AI Processing Function (The core logic) ---

def process_analysis_request(uploaded_file):
    """Handles file saving, analysis, and cleanup."""
    fs = FileSystemStorage(location=settings.MEDIA_ROOT)
    filename = fs.save(uploaded_file.name, uploaded_file)
    file_path = fs.path(filename)

    try:
        # Run the analysis using your service file
        analysis_result = analyze_egg_fertility(file_path)
        return analysis_result

    except Exception as e:
        return {'fertile': False, 'confidence': 0.0, 'status': f'Server processing error: {e}'}

    finally:
        # Clean up: Delete the temporary file after analysis
        if os.path.exists(file_path):
            fs.delete(filename)

# --- View that handles form submission and rendering ---

def upload_image(request):
    context = {'result': None, 'error': None}
    
    if request.method == 'POST':
        if 'image' not in request.FILES:
            context['error'] = 'No image file provided.'
        else:
            uploaded_file = request.FILES['image']
            analysis_result = process_analysis_request(uploaded_file)

            if 'status' in analysis_result and 'Error' in analysis_result['status']:
                 context['error'] = analysis_result['status']
            else:
                 context['result'] = analysis_result
                 
    # Render the form (and the results if a POST occurred)
    return render(request, 'detection/upload.html', context)


# --- API Endpoint (Optional, if needed later) ---
@csrf_exempt
def api_predict(request):
    if request.method != 'POST' or 'image' not in request.FILES:
        return JsonResponse({'error': 'Invalid request or missing image.'}, status=400)
    
    analysis_result = process_analysis_request(request.FILES['image'])
    
    if 'status' in analysis_result and 'Error' in analysis_result['status']:
        return JsonResponse({'error': analysis_result['status']}, status=500)
        
    return JsonResponse(analysis_result)