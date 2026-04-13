import pytest
from src.domain.model.role import Role


class TestRole:
    def test_role_user_exists(self):
        assert hasattr(Role, "USER")

    def test_role_assistant_exists(self):
        assert hasattr(Role, "ASSISTANT")

    def test_role_system_exists(self):
        assert hasattr(Role, "SYSTEM")

    def test_role_user_value(self):
        assert Role.USER.value == "user"

    def test_role_assistant_value(self):
        assert Role.ASSISTANT.value == "assistant"

    def test_role_system_value(self):
        assert Role.SYSTEM.value == "system"

    def test_role_is_iterable(self):
        roles = list(Role)
        assert len(roles) == 3
        assert Role.USER in roles
        assert Role.ASSISTANT in roles
        assert Role.SYSTEM in roles

    def test_role_from_string(self):
        assert Role("user") == Role.USER
        assert Role("assistant") == Role.ASSISTANT
        assert Role("system") == Role.SYSTEM

    def test_role_from_string_invalid(self):
        with pytest.raises(ValueError):
            Role("invalid_role")
