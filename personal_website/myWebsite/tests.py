from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage


class HomePageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI-Powered')

    def test_home_page_displays_chat_launcher(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'class="chat-launcher"')
        self.assertContains(response, 'Chat with AI')

    def test_contact_form_saves_message(self):
        response = self.client.post(reverse('home'), {
            'name': 'Test User',
            'email': 'test@example.com',
            'message': 'I would like to discuss a project.',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_form_rejects_blank_message(self):
        response = self.client.post(reverse('home'), {
            'name': '',
            'email': '',
            'message': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_chat_answers_questions_about_services(self):
        response = self.client.post(reverse('chat'), {'message': 'What services do you offer?'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('website and mobile app development', response.json()['reply'])

    def test_chat_requires_a_message(self):
        response = self.client.post(reverse('chat'), {'message': '   '})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Please enter a message.')

    def test_chat_rejects_messages_over_1000_characters(self):
        response = self.client.post(reverse('chat'), {'message': 'a' * 1001})
        self.assertEqual(response.status_code, 400)
        self.assertIn('under 1,000 characters', response.json()['error'])
