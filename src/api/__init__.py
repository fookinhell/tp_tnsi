"""API layer - REST API and Swagger documentation."""

from src.api.app import create_app, create_default_app

__all__ = ["create_app", "create_default_app"]
