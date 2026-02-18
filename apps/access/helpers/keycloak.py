import logging

import requests
from django.conf import settings
from rest_framework import serializers

logger = logging.getLogger(__name__)


class KeycloakService:
    """Service to handle Keycloak interactions."""

    @staticmethod
    def create_user(user_token, phone_number, name, user_type):
        """
        Create a new user in Keycloak.

        This function creates a new user in Keycloak with the provided details. It uses
        the `KeycloakAdmin` instance to make the request. The user is created with the email,
        first name, last name, and phone number provided. The phone number is also set as
        a user attribute.
        """

        url = f"{settings.KEYCLOAK_BACKEND_URL}api/access/create-user/"
        token = user_token
        user_data = {"name": name, "phone_number": phone_number, "user_type": user_type}

        try:
            response = requests.post(url=url, headers={"Authorization": f"Bearer {token}"}, json=user_data)
            if response.status_code == 200:
                response_data = response.json()
                keycloak_id = response_data["data"]["keycloak_id"]
                return keycloak_id
            else:
                logger.error(f"[Keycloak] Error in Creating User - {response.text}")
                raise serializers.ValidationError("Something Went Wrong !")

        except Exception as e:
            if "User exists with same username" in str(e):
                raise serializers.ValidationError("Unable to  create user, try with another phone number")
            logger.error(f"[Keycloak] Error in Creating User - {e}")
            raise serializers.ValidationError("Something Went Wrong !")

    @staticmethod
    def update_user(json, auth):
        """
        Updates the user instance and synchronizes the changes with the Keycloak backend.
        """

        url = f"{settings.KEYCLOAK_BACKEND_URL}api/access/update-user/"
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {auth}"}

        try:
            requests.post(url=url, headers=headers, json=json)
        except Exception as e:
            logger.error(f"[Keycloak] Error in Updating User - {e}")
            raise serializers.ValidationError("Failed to update user")
