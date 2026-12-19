import pytest
from fastapi.testclient import TestClient


class TestSignupHappyPath:
    """Tests for successful signup scenarios."""

    def test_signup_new_participant(self, client):
        """Test successful signup of a new participant."""
        response = client.post(
            "/activities/Tennis/signup",
            params={"email": "newstudent@mergington.edu"}
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert "newstudent@mergington.edu" in result["message"]
        assert "Tennis" in result["message"]

    def test_signup_adds_to_participants(self, client, sample_participant):
        """Test that signup actually adds participant to activity."""
        # Get initial state
        activities_before = client.get("/activities").json()
        participants_before = activities_before["Tennis"]["participants"].copy()
        
        # Signup
        client.post("/activities/Tennis/signup", params={"email": sample_participant})
        
        # Verify participant was added
        activities_after = client.get("/activities").json()
        participants_after = activities_after["Tennis"]["participants"]
        
        assert sample_participant in participants_after
        assert len(participants_after) == len(participants_before) + 1

    def test_signup_to_different_activities(self, client):
        """Test that same participant can signup to different activities."""
        email = "versatile@mergington.edu"
        
        response1 = client.post("/activities/Chess%20Club/signup", params={"email": email})
        response2 = client.post("/activities/Tennis/signup", params={"email": email})
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        activities = client.get("/activities").json()
        assert email in activities["Chess Club"]["participants"]
        assert email in activities["Tennis"]["participants"]


class TestSignupEdgeCases:
    """Tests for signup error scenarios."""

    def test_signup_duplicate_participant(self, client, duplicate_participant):
        """Test that duplicate signup is rejected."""
        # duplicate_participant (michael@mergington.edu) is already in Chess Club
        response = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": duplicate_participant}
        )
        
        assert response.status_code == 400
        result = response.json()
        assert "already signed up" in result["detail"].lower()

    def test_signup_nonexistent_activity(self, client):
        """Test that signup to non-existent activity fails."""
        response = client.post(
            "/activities/Nonexistent%20Activity/signup",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()

    def test_signup_multiple_duplicates(self, client):
        """Test that duplicate signup consistently fails."""
        email = "duplicate@mergington.edu"
        activity = "Tennis"
        
        # First signup should succeed
        response1 = client.post(f"/activities/{activity}/signup", params={"email": email})
        assert response1.status_code == 200
        
        # Second signup should fail
        response2 = client.post(f"/activities/{activity}/signup", params={"email": email})
        assert response2.status_code == 400
        
        # Third attempt should also fail
        response3 = client.post(f"/activities/{activity}/signup", params={"email": email})
        assert response3.status_code == 400


class TestUnregisterHappyPath:
    """Tests for successful unregister scenarios."""

    def test_unregister_existing_participant(self, client):
        """Test successful unregistration of a participant."""
        email = "michael@mergington.edu"
        activity = "Chess%20Club"
        
        response = client.delete(f"/activities/{activity}/unregister", params={"email": email})
        
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert email in result["message"]

    def test_unregister_removes_participant(self, client):
        """Test that unregister actually removes participant."""
        email = "michael@mergington.edu"
        
        # Verify participant is there
        activities_before = client.get("/activities").json()
        assert email in activities_before["Chess Club"]["participants"]
        
        # Unregister
        client.delete("/activities/Chess%20Club/unregister", params={"email": email})
        
        # Verify participant is gone
        activities_after = client.get("/activities").json()
        assert email not in activities_after["Chess Club"]["participants"]

    def test_unregister_then_resign(self, client):
        """Test that participant can re-signup after unregistering."""
        email = "resilient@mergington.edu"
        activity = "Tennis"
        
        # Signup
        response1 = client.post(f"/activities/{activity}/signup", params={"email": email})
        assert response1.status_code == 200
        
        # Unregister
        response2 = client.delete(f"/activities/{activity}/unregister", params={"email": email})
        assert response2.status_code == 200
        
        # Re-signup should succeed
        response3 = client.post(f"/activities/{activity}/signup", params={"email": email})
        assert response3.status_code == 200
        
        activities = client.get("/activities").json()
        assert email in activities[activity]["participants"]


class TestUnregisterEdgeCases:
    """Tests for unregister error scenarios."""

    def test_unregister_nonexistent_participant(self, client):
        """Test that unregistering non-existent participant fails."""
        response = client.delete(
            "/activities/Tennis/unregister",
            params={"email": "nonexistent@mergington.edu"}
        )
        
        assert response.status_code == 400
        result = response.json()
        assert "not registered" in result["detail"].lower()

    def test_unregister_nonexistent_activity(self, client):
        """Test that unregistering from non-existent activity fails."""
        response = client.delete(
            "/activities/Nonexistent%20Activity/unregister",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()

    def test_unregister_twice(self, client):
        """Test that unregistering twice fails."""
        email = "michael@mergington.edu"
        activity = "Chess%20Club"
        
        # First unregister should succeed
        response1 = client.delete(f"/activities/{activity}/unregister", params={"email": email})
        assert response1.status_code == 200
        
        # Second unregister should fail
        response2 = client.delete(f"/activities/{activity}/unregister", params={"email": email})
        assert response2.status_code == 400
