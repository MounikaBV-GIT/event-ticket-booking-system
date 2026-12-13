from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
User = get_user_model()
from rest_framework_simplejwt.tokens import RefreshToken

class UserRegistrationTest(APITestCase):

    def test_customer_can_register(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'newcustomer',
                'email': 'customer@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertTrue(
            response.data['username'] == 'newcustomer'
        )
    def test_registration_fails_when_passwords_do_not_match(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'customer2',
                'email': 'customer2@example.com',
                'password': 'StrongPass123!',
                'password2': 'DifferentPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_fails_with_duplicate_username(self):
        self.client.post(
            '/api/accounts/register/',
            {
                'username': 'existinguser',
                'email': 'first@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'existinguser',
                'email': 'second@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_fails_with_duplicate_email(self):
        self.client.post(
            '/api/accounts/register/',
            {
                'username': 'customer3',
                'email': 'same@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'customer4',
                'email': 'same@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_password_is_stored_as_hashed_value(self):
        self.client.post(
            '/api/accounts/register/',
            {
                'username': 'secureuser',
                'email': 'secure@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        user = User.objects.get(username='secureuser')

        self.assertNotEqual(
            user.password,
            'StrongPass123!'
        )

        self.assertTrue(
            user.check_password('StrongPass123!')
        )
    def test_public_registration_cannot_create_admin(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'fakeadmin',
                'email': 'fakeadmin@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

        user = User.objects.get(username='fakeadmin')

        self.assertEqual(user.role, 'CUSTOMER')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
    def test_registration_fails_when_required_fields_are_missing(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'incompleteuser'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_fails_with_invalid_email(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'invalidemailuser',
                'email': 'not-an-email',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_fails_when_email_is_missing(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'noemailuser',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_fails_with_blank_email(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'blankemailuser',
                'email': '',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_rejects_email_with_different_case(self):
        self.client.post(
            '/api/accounts/register/',
            {
                'username': 'emailuser1',
                'email': 'duplicate@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'emailuser2',
                'email': 'DUPLICATE@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_rejects_username_with_different_case(self):
        self.client.post(
            '/api/accounts/register/',
            {
                'username': 'NewCustomer',
                'email': 'firstuser@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'newcustomer',
                'email': 'seconduser@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)
    def test_registration_trims_username_spaces(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': '  spaceduser  ',
                'email': 'spaced@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 201)

        user = User.objects.get(username='spaceduser')
        self.assertIsNotNone(user)
    def test_customer_can_register_using_auth_endpoint(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'username': 'authcustomer',
                'email': 'authcustomer@example.com',
                'password': 'StrongPass123!',
                'password2': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertEqual(response.data['username'], 'authcustomer')
    def test_customer_can_login_using_auth_endpoint(self):
        user = User.objects.create_user(
            username='authloginuser',
            email='authlogin@example.com',
            password='StrongPass123!'
        )

        response = self.client.post(
            '/api/auth/login/',
            {
                'username': 'authloginuser',
                'password': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        
class UserLoginTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='loginuser',
            email='login@example.com',
            password='StrongPass123!',
            role='CUSTOMER'
        )

    def test_user_can_login_with_valid_credentials(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'loginuser',
                'password': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    def test_login_fails_with_incorrect_password(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'loginuser',
                'password': 'WrongPassword123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)
    def test_login_fails_with_nonexistent_username(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'unknownuser',
                'password': 'StrongPass123!'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)
    def test_login_fails_when_credentials_are_missing(self):
        response = self.client.post(
            '/api/accounts/login/',
            {},
            format='json'
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn('access', response.data)
        self.assertNotIn('refresh', response.data)
    def test_user_can_refresh_access_token(self):
        response = self.client.post(
            '/api/accounts/login/',
            {
                'username': 'loginuser',
                'password': 'StrongPass123!'
            },
            format='json'
        )

        refresh_token = response.data['refresh']

        refresh_response = self.client.post(
            '/api/accounts/token/refresh/',
            {
                'refresh': refresh_token
            },
            format='json'
        )

        self.assertEqual(refresh_response.status_code, 200)
        self.assertIn('access', refresh_response.data)
    def test_refresh_fails_with_invalid_token(self):
        response = self.client.post(
            '/api/accounts/token/refresh/',
            {
                'refresh': 'invalid.refresh.token'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn('access', response.data)
    def test_registration_fails_with_weak_password(self):
        response = self.client.post(
            '/api/accounts/register/',
            {
                'username': 'weakuser',
                'email': 'weak@example.com',
                'password': '123',
                'password2': '123'
            },
            format='json'
        )

        self.assertEqual(response.status_code, 400)