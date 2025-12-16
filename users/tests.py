from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import UserBlock, Profile
from django.urls import reverse

class UserBlockTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_a = User.objects.create_user(username='userA', password='password123')
        self.user_b = User.objects.create_user(username='userB', password='password123')
        
        Profile.objects.get_or_create(user=self.user_a)
        Profile.objects.get_or_create(user=self.user_b)

    def test_block_user_functionality(self):
        
        self.client.login(username='userA', password='password123')
        
        url = reverse('block_user', args=[self.user_b.id])
        response = self.client.get(url, follow=True) 
        
        self.assertEqual(response.status_code, 200)
        
        self.assertTrue(UserBlock.objects.filter(blocker=self.user_a, blocked=self.user_b).exists())
        
        self.client.get(url, follow=True)
        
        self.assertFalse(UserBlock.objects.filter(blocker=self.user_a, blocked=self.user_b).exists())

    def test_cannot_block_self(self):
        self.client.login(username='userA', password='password123')
        
        url = reverse('block_user', args=[self.user_a.id])
        self.client.get(url)
        
        self.assertFalse(UserBlock.objects.filter(blocker=self.user_a, blocked=self.user_a).exists())