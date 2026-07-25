from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage


@override_settings(SECURE_SSL_REDIRECT=False)
class PortfolioViewTests(TestCase):
	def setUp(self):
		self.user_model = get_user_model()
		self.staff_user = self.user_model.objects.create_user(
			username='adminstaff',
			password='SafePass123!',
			is_staff=True,
		)
		self.normal_user = self.user_model.objects.create_user(
			username='regularuser',
			password='SafePass123!',
			is_staff=False,
		)

	def test_contact_form_valid_submission_is_saved(self):
		payload = {
			'name': 'Prince',
			'email': 'prince@example.com',
			'subject': 'Opportunity',
			'message': 'I would like to connect.',
		}
		response = self.client.post(reverse('contact'), data=payload, follow=True)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(ContactMessage.objects.count(), 1)
		self.assertContains(response, 'Your message has been sent successfully')

	def test_contact_form_invalid_data_shows_errors(self):
		payload = {
			'name': '',
			'email': 'invalid-email',
			'subject': '',
			'message': '',
		}
		response = self.client.post(reverse('contact'), data=payload)

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Please review the form and correct the highlighted fields.')
		self.assertEqual(ContactMessage.objects.count(), 0)

	def test_social_links_render_real_profiles_with_safe_target_attributes(self):
		response = self.client.get(reverse('home'))

		self.assertContains(response, 'https://github.com/prrincetomar')
		self.assertContains(response, 'https://www.linkedin.com/in/prrincetomar/')
		self.assertContains(response, 'https://leetcode.com/u/prrincetomar/')
		self.assertContains(response, 'target="_blank" rel="noopener noreferrer"')

	def test_admin_login_staff_redirects_to_admin_dashboard(self):
		response = self.client.post(
			reverse('admin_login'),
			data={'username': 'adminstaff', 'password': 'SafePass123!'},
		)
		self.assertEqual(response.status_code, 302)
		self.assertTrue(response.url.startswith('/admin/'))

	def test_admin_login_non_staff_is_rejected(self):
		response = self.client.post(
			reverse('admin_login'),
			data={'username': 'regularuser', 'password': 'SafePass123!'},
			follow=True,
		)
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'You are authenticated, but admin access is restricted to authorized staff accounts.')

	def test_resume_download_endpoint_returns_pdf(self):
		response = self.client.get(reverse('download_resume'))
		self.assertEqual(response.status_code, 200)
		self.assertEqual(response['Content-Type'], 'application/pdf')

	def test_robots_and_sitemap_endpoints(self):
		robots_response = self.client.get(reverse('robots_txt'))
		sitemap_response = self.client.get(reverse('sitemap_xml'))

		self.assertEqual(robots_response.status_code, 200)
		self.assertIn('Sitemap: /sitemap.xml', robots_response.content.decode())
		self.assertEqual(sitemap_response.status_code, 200)
		self.assertIn('<urlset', sitemap_response.content.decode())
