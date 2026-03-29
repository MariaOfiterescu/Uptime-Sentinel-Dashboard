from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Website, StatusLog
from django.contrib.auth.models import User
import io
from contextlib import redirect_stdout


class WebsiteModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')

    def test_create_website(self): 
        """Test if a website object is correctly created in the database."""
        website = Website.objects.create(
            user=self.user,
            url="https://google.com",
            alias="Google",
            is_active=False
        )
        self.assertEqual(website.alias, "Google")
        self.assertEqual(str(website), "Google")


class WebsiteAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='apiuser', password='password123')
        self.client.force_authenticate(user=self.user)
        
        self.site = Website.objects.create(
            user=self.user,
            url="https://test.com",
            alias="Test Site",
            is_active=True
        )
        self.url = reverse('website-list') 

    def test_get_websites_list_success(self):
        """Verify that an authenticated user can successfully retrieve their website list."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(str(self.site), "Test Site")

    def test_user_cannot_see_others_websites(self):
        """
        Security Test: Ensure that a user cannot see websites 
        belonging to other users.
        """
        other_user = User.objects.create_user(username='hacker', password='password123')
        self.client.force_authenticate(user=other_user)
        
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_create_website_api(self):
        """Verify creating a new website via POST request."""
        data = {
            "url": "https://newsite.ro",
            "alias": "New Site",
            "check_interval": 10
        }
        response = self.client.post(self.url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Website.objects.filter(user=self.user).count(), 2)

class UptimeSentinelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='monitor_admin', password='password123')
        self.site = Website.objects.create(
            user=self.user,
            url="https://google.com",
            alias="Google Main",
            is_active=True
        )

    def test_website_string_representation(self):
        """Test the __str__ method of the Website model."""
        self.assertEqual(str(self.site), "Google Main")
        
        self.site.alias = None
        self.site.save()
        self.assertEqual(str(self.site), "https://google.com")

   
    def test_status_log_ordering(self):
        """Verify that status logs are ordered correctly by ID."""
        StatusLog.objects.create(website=self.site, status_code=200, is_up=True)
        StatusLog.objects.create(website=self.site, status_code=500, is_up=False)
        
        latest_log = StatusLog.objects.latest('id')
        self.assertFalse(latest_log.is_up)
   
    def test_observer_alert_on_down(self):
        """
        Verify that an alert message is printed to the console 
        only when the website status is DOWN (is_up=False).
        """
        f = io.StringIO()
        with redirect_stdout(f):
            StatusLog.objects.create(
                website=self.site, 
                status_code=404, 
                is_up=False
            )
        
        output = f.getvalue()
        self.assertIn("ALERT: The site https://google.com is DOWN!", output)

    def test_no_alert_on_up(self):
        """
        Verify that no alert is triggered when the website status is UP.
        """
        f = io.StringIO()
        with redirect_stdout(f):
            StatusLog.objects.create(
                website=self.site, 
                status_code=200, 
                is_up=True
            )
        
        output = f.getvalue()
        self.assertNotIn("ALERT", output)