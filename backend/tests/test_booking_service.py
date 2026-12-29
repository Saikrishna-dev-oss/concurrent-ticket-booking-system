from app.services import booking_service


def test_get_user_bookings_success(monkeypatch):

    # Arrange: Prepare sample booking data
    sample_bookings = [
        {
            "booking_id": 7,
            "user_id": 1,
            "event_name": "Tech Conference",
            "seat_number": "A1",
            "status": "CONFIRMED"
        }
    ]

    # Mock the repository function
    def mock_get_user_bookings(user_id):
        return sample_bookings

    monkeypatch.setattr(
        booking_service,
        "get_user_bookings_repository",
        mock_get_user_bookings
    )

    # Act: Call the service
    result = booking_service.get_user_bookings(1)

    # Assert: Verify the result
    assert result["status_code"] == 200
    assert result["body"]["user_id"] == 1
    assert result["body"]["bookings"] == sample_bookings


def test_get_user_bookings_empty(monkeypatch):

    # Arrange
    def mock_get_user_bookings(user_id):
        return []

    monkeypatch.setattr(
        booking_service,
        "get_user_bookings_repository",
        mock_get_user_bookings
    )

    # Act
    result = booking_service.get_user_bookings(2)

    # Assert
    assert result["status_code"] == 200
    assert result["body"]["user_id"] == 2
    assert result["body"]["bookings"] == []


def test_get_user_bookings_user_not_found(monkeypatch):

    # Arrange
    def mock_get_user_bookings(user_id):
        return None

    monkeypatch.setattr(
        booking_service,
        "get_user_bookings_repository",
        mock_get_user_bookings
    )

    # Act
    result = booking_service.get_user_bookings(99999)

    # Assert
    assert result["status_code"] == 404
    assert result["body"]["success"] is False
    assert result["body"]["message"] == "User not found"
