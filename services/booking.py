from typing import Dict, Tuple
from config import Config
from models import Booking

class BookingServiceError(Exception):
    """Custom exception for errors relating to booking service logic."""
    pass

class BookingService:
    """Service class handling business logic for Homekaro bookings."""

    @staticmethod
    def validate_booking_data(city: str, building_category: str) -> None:
        """
        Validates the provided city and building category against configuration.

        :param city: The city name.
        :param building_category: The building category name.
        :raises BookingServiceError: If city or category within the provided data is invalid.
        """
        if city not in Config.CITIES:
            raise BookingServiceError(f"Invalid city: {city}. Managed cities are {Config.CITIES}")
        
        if building_category not in Config.BUILDING_CATEGORIES:
            raise BookingServiceError(
                f"Invalid building category: {building_category}. "
                f"Valid categories are {list(Config.BUILDING_CATEGORIES.keys())}"
            )

    @staticmethod
    def calculate_inspection_fee(building_category: str) -> float:
        """
        Calculates the inspection fee based on the building category.

        :param building_category: The building category name.
        :return: The calculated fee amount.
        """
        # Data was implicitly validated if following standard flow, but ensure integrity.
        category_data = Config.BUILDING_CATEGORIES.get(building_category)
        if not category_data:
            return 0.0
        
        return float(category_data['fee'])

    @staticmethod
    def prepare_booking_params(
        owner_id: int, 
        city: str, 
        building_category: str, 
        location_address: str, 
        defect_description: str
    ) -> Dict[str, object]:
        """
        Validates inputs and prepares a dictionary suitable for initializing a Booking model.

        :param owner_id: ID of the owner creating the booking.
        :param city: City where service is requested.
        :param building_category: Category of building.
        :param location_address: Exact address.
        :param defect_description: Description of the defect.
        :return: Dictionary containing validated booking parameters and calculated fee.
        :raises BookingServiceError: If validation fails.
        """
        BookingService.validate_booking_data(city, building_category)
        fee = BookingService.calculate_inspection_fee(building_category)

        return {
            "owner_id": owner_id,
            "city": city,
            "building_category": building_category,
            "location_address": location_address,
            "defect_description": defect_description,
            "is_paid": False  # Initial state, assumes payment happens explicitly later
        }