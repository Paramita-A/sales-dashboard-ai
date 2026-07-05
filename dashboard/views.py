import json
import os

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import UploadedDataset, AIConversation
from .forms import CSVUploadForm, AskAIForm
from .utils.data_processor import process_csv
from .utils.ai_helper import ask_about_data, get_auto_insights


# ── Auth ─────────────────────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created! Upload your first dataset.')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'dashboard/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        user = authenticate(request,
                            username=request.POST.get('username'),
                            password=request.POST.get('password'))
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ── Home (dataset history) ────────────────────────────────────────────

@login_required
def home(request):
    datasets = UploadedDataset.objects.filter(user=request.user)
    return render(request, 'dashboard/home.html', {'datasets': datasets})


# ── Upload ────────────────────────────────────────────────────────────

@login_required
def upload_csv(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset      = form.save(commit=False)
            dataset.user = request.user

            # Save the file first so we have a path to process
            dataset.file_size = request.FILES['file'].size
            dataset.save()

            # Process the CSV
            result = process_csv(dataset.file.path)

            if result.get('error'):
                dataset.delete()   # remove the saved file record on failure
                messages.error(request, result['error'])
                return render(request, 'dashboard/upload.html', {'form': form})

            # Store metadata in model
            dataset.row_count = result['row_count']
            dataset.col_count = len(result['columns'])
            dataset.columns   = ','.join(result['columns'])
            dataset.save()

            messages.success(request, f'"{dataset.name}" uploaded successfully. Dashboard is ready.')
            return redirect('dashboard_view', pk=dataset.pk)
    else:
        form = CSVUploadForm()
    return render(request, 'dashboard/upload.html', {'form': form})


# ── Dashboard ─────────────────────────────────────────────────────────

@login_required
def dashboard_view(request, pk):
    dataset = get_object_or_404(UploadedDataset, pk=pk, user=request.user)
    result  = process_csv(dataset.file.path)

    if result.get('error'):
        messages.error(request, result['error'])
        return redirect('home')

    # Auto-generate insights on first visit (Gemini call)
    auto_insights = get_auto_insights(result['ai_context'])

    # Past conversations for this dataset
    conversations = dataset.conversations.all()[:10]

    context = {
        'dataset':          dataset,
        'kpis':             result['kpis'],
        'top_products':     result['top_products'],
        'auto_insights':    auto_insights['insights'],
        'conversations':    conversations,
        'ask_form':         AskAIForm(),

        # Serialize chart data as JSON for Chart.js in the template
        'monthly_json':     json.dumps(result['charts']['monthly_revenue']),
        'category_json':    json.dumps(result['charts']['category_revenue']),
        'region_json':      json.dumps(result['charts']['region_revenue']),

        # Pass ai_context as hidden field value so the ask endpoint can use it
        'ai_context':       result['ai_context'],
    }
    return render(request, 'dashboard/dashboard.html', context)


# ── Ask AI (AJAX POST) ────────────────────────────────────────────────

@login_required
@require_POST
def ask_ai(request, pk):
    dataset = get_object_or_404(UploadedDataset, pk=pk, user=request.user)
    form    = AskAIForm(request.POST)

    if not form.is_valid():
        return JsonResponse({'error': 'Invalid question.'}, status=400)

    question   = form.cleaned_data['question']
    ai_context = request.POST.get('ai_context', '')

    result = ask_about_data(question, ai_context)

    if result['error']:
        return JsonResponse({'error': result['error']}, status=500)

    # Save conversation to DB
    AIConversation.objects.create(
        dataset  = dataset,
        question = question,
        answer   = result['answer'],
    )

    return JsonResponse({'answer': result['answer'], 'question': question})


# ── Delete dataset ────────────────────────────────────────────────────

@login_required
def delete_dataset(request, pk):
    dataset = get_object_or_404(UploadedDataset, pk=pk, user=request.user)
    if request.method == 'POST':
        # Remove the actual file from disk too
        if dataset.file and os.path.exists(dataset.file.path):
            os.remove(dataset.file.path)
        dataset.delete()
        messages.success(request, 'Dataset deleted.')
        return redirect('home')
    return render(request, 'dashboard/confirm_delete.html', {'dataset': dataset})
