from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .models import ContactMessage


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
