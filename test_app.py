import unittest
from app import app

class CampusHubTests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "unhealthy")

    def test_status(self):
        response = self.client.get("/status")
        self.assertEqual(response.status_code, 200)

    def test_server_info(self):
        response = self.client.get("/server-info")
        self.assertEqual(response.status_code, 200)
        self.assertIn("hostname", response.get_json())

    def test_not_found(self):
        response = self.client.get("/invalid-page")
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main()
