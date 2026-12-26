import unittest
from app import app, limiter

class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        from app import app  # Eğer app modülünü import etmediyseniz
        app.config['TESTING'] = True
        self.app = app.test_client()
        self.app.testing = True
        limiter.reset()  # each test starts with a fresh rate limit

    def test_home(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"API is running", response.data)

    def test_health(self):
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"healthy", response.data)

    def test_mask_endpoint_no_text(self):
        response = self.app.post('/mask', json={})
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"No text provided", response.data)

    def test_mask_endpoint_valid_text(self):
        response = self.app.post('/mask', json={"text": "My email is test@example.com", "mode": "partial"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"masked_text", response.data)

    def test_mask_endpoint_with_details(self):
        response = self.app.post('/mask', json={"text": "My email is test@example.com", "mode": "full", "return_details": True})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"details", response.data)

    def test_mask_does_not_return_another_request(self):
        first = self.app.post('/mask', json={"text": "Write to first@example.com", "mode": "full"})
        second = self.app.post('/mask', json={"text": "Write to second@example.com", "mode": "full"})
        self.assertEqual(first.get_json()["original_text"], "Write to first@example.com")
        self.assertEqual(second.get_json()["original_text"], "Write to second@example.com")

    def test_mask_does_not_log_the_text(self):
        with self.assertLogs(level='INFO') as logs:
            self.app.post('/mask', json={"text": "Write to secret@example.com"})
        self.assertNotIn("secret@example.com", " ".join(logs.output))

    def test_redact_full_mode(self):
        response = self.app.post('/redact', json={"text": "Write to john.doe@company.com", "mode": "full"})
        self.assertEqual(response.get_json()["text"], "Write to [REDACTED:EMAIL]")

if __name__ == '__main__':
    unittest.main()
