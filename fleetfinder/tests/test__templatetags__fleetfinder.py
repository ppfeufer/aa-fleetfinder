"""
Test the apps' template tags
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# Django
from django.test import override_settings

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Finder
from fleetfinder.templatetags.fleetfinder import fleetfinder_sri, get_item


class TestFleetfinderSri(NoSocketsTestCase):
    """
    Test the fleetfinder_sri template tag
    """

    @patch("fleetfinder.templatetags.fleetfinder.sri")
    def test_uses_sri_attrs_when_available(self, mock_sri) -> None:
        """
        Test the django-sri >= 1 sri_attrs branch
        """

        mock_sri.sri_attrs.return_value = (
            'integrity="sha384-test" crossorigin="anonymous"'
        )

        result = fleetfinder_sri(path="css/fleetfinder.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri.sri_attrs.assert_called_once_with("css/fleetfinder.min.css")

    @override_settings(USE_SRI=False)
    @patch(
        "fleetfinder.templatetags.fleetfinder.sri",
        new=SimpleNamespace(),
    )
    def test_returns_empty_when_sri_disabled(self) -> None:
        """
        Test the legacy branch with SRI disabled
        """

        result = fleetfinder_sri(path="css/fleetfinder.min.css")

        self.assertEqual(first=result, second="")

    @override_settings(USE_SRI=True)
    @patch("fleetfinder.templatetags.fleetfinder.flatatt")
    def test_returns_integrity_attributes_when_sri_enabled(self, mock_flatatt) -> None:
        """
        Test the legacy branch with SRI enabled
        """

        mock_flatatt.return_value = 'integrity="sha384-test" crossorigin="anonymous"'
        mock_sri_integrity_static = MagicMock(return_value="sha384-test")
        legacy_sri = SimpleNamespace(sri_integrity_static=mock_sri_integrity_static)

        with patch(
            "fleetfinder.templatetags.fleetfinder.sri",
            new=legacy_sri,
        ):
            result = fleetfinder_sri(path="css/fleetfinder.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri_integrity_static.assert_called_once_with("css/fleetfinder.min.css")
        mock_flatatt.assert_called_once_with(
            {"integrity": "sha384-test", "crossorigin": "anonymous"}
        )


class TestGetItem(NoSocketsTestCase):
    """
    Test the `get_item` template tag
    """

    def test_returns_value_for_existing_key(self):
        """
        Test should return the value for an existing key

        :return:
        :rtype:
        """

        dictionary = {"key1": "value1", "key2": "value2"}
        result = get_item(dictionary, "key1")

        self.assertEqual(result, "value1")

    def test_returns_none_for_non_existing_key(self):
        """
        Test should return None for a non-existing key

        :return:
        :rtype:
        """

        dictionary = {"key1": "value1", "key2": "value2"}
        result = get_item(dictionary, "key3")

        self.assertIsNone(result)

    def test_returns_none_for_empty_dictionary(self):
        """
        Test should return None for an empty dictionary

        :return:
        :rtype:
        """

        dictionary = {}
        result = get_item(dictionary, "key1")

        self.assertIsNone(result)

    def test_returns_none_for_none_dictionary(self):
        """
        Test should return None for a None dictionary

        :return:
        :rtype:
        """

        dictionary = None
        result = get_item(dictionary, "key1")

        self.assertIsNone(result)
