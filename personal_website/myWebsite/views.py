import re

from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import ContactMessage


def _chat_response(message):
    normalized = message.lower()

    if any(word in normalized for word in ('service', 'offer', 'help with')):
        return (
            'Amul offers website and mobile app development, AI chatbots, Python '
            'development, content creation, graphic design, and career guidance. '
            'Which area would you like to explore?'
        )
    if any(word in normalized for word in ('project', 'work', 'portfolio', 'vedabase', 'sadhana')):
        return (
            'Featured work includes the Vedabase Study App for Vedic literature '
            'and the Sadhana Card App for tracking daily spiritual practice. '
            'You can discuss a project using the contact form below.'
        )
    if any(word in normalized for word in ('career', 'resume', 'interview', 'job', 'mentor')):
        return (
            'Amul provides career guidance for IT professionals, including resume '
            'reviews, interview coaching, career transitions, and upskilling.'
        )
    if any(word in normalized for word in ('contact', 'email', 'phone', 'hire', 'quote', 'cost', 'price')):
        return (
            'You can reach Amul at amulgh76@gmail.com or +91 9557849475. '
            'Share a few details in the contact form and he can discuss your needs.'
        )
    if re.search(r'\b(?:hello|hi|hey|good morning|good afternoon)\b', normalized):
        return (
            "Hi! I'm Amul's website assistant. Ask me about his services, projects, "
            'career guidance, or how to get in touch.'
        )

    return (
        "I can help with questions about Amul's services, featured projects, "
        'career guidance, or contact details. What would you like to know?'
    )


@require_POST
def chat(request):
    message = request.POST.get('message', '').strip()
    if not message:
        return JsonResponse({'error': 'Please enter a message.'}, status=400)
    if len(message) > 1000:
        return JsonResponse(
            {'error': 'Please keep your message under 1,000 characters.'},
            status=400,
        )
    return JsonResponse({'reply': _chat_response(message)})


def home(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message_text = request.POST.get('message', '').strip()

        if not name or not email or not message_text:
            messages.error(request, 'Please complete all fields.')
        else:
            ContactMessage.objects.create(
                name=name,
                email=email,
                message=message_text,
            )
            send_mail(
                subject=f'Website inquiry from {name}',
                message=f'From: {name} <{email}>\n\n{message_text}',
                from_email=None,
                recipient_list=['amulgh76@gmail.com'],
                fail_silently=True,
            )
            messages.success(request, 'Thank you! Your message has been sent.')
            return redirect('home')

    faq_questions = [
        'What services do you offer?',
        'How can I request an AI consultation?',
        'Do you offer ongoing support after project delivery?',
        'What is your typical project timeline?',
        'Can you help me transition into a new IT career?',
    ]
    return render(request, 'myWebsite/index.html', {'faq_questions': faq_questions})
