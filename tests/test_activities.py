import pytest
from fastapi.testclient import TestClient


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_activities_success(self, client):
        """Test successful retrieval of all activities."""
        response = client.get("/activities")
        assert response.status_code == 200
        
        activities = response.json()
        assert isinstance(activities, dict)
        assert len(activities) >= 9
        
    def test_get_activities_structure(self, client):
        """Test that activities have correct structure."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str)
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)
            assert isinstance(activity_data["max_participants"], int)

    def test_get_activities_contains_known_activities(self, client):
        """Test that all expected activities are present."""
        response = client.get("/activities")
        activities = response.json()
        
        expected_activities = [
            "Chess Club", "Programming Class", "Gym Class",
            "Basketball", "Tennis", "Drama Club",
            "Art Studio", "Debate Team", "Science Club"
        ]
        
        for activity in expected_activities:
            assert activity in activities


class TestRootRedirect:
    """Tests for GET / endpoint."""

    def test_root_redirect(self, client):
        """Test that root path redirects to static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"

    def test_root_redirect_with_follow(self, client):
        """Test that following redirect works."""
        response = client.get("/", follow_redirects=True)
        assert response.status_code == 200
