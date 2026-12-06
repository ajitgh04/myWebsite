from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage


class HomePageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI-Powered')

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
