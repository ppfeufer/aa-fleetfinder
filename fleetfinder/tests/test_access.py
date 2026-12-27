"""
Test checks for access to fleetfinder
"""

# Standard Library
from http import HTTPStatus

# Django
from django.urls import reverse

# Alliance Auth
from allianceauth.groupmanagement.models import Group
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA Fleet Finder
from fleetfinder.tests import random_id


class TestAccess(NoSocketsTestCase):
    """
    Testing module access
    """

    @classmethod
    def setUpClass(cls) -> None:
        """
        Set up groups and users
        """

        super().setUpClass()

        cls.group = Group.objects.create(name="Starfleet Officers")

        # User cannot access fleetfinder
        cls.user_1001 = AuthUtils.create_user(username="Miles O'Brien")
        AuthUtils.add_main_character_2(
            user=cls.user_1001,
            name="Miles O'Brien",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )

        # User can access fleetfinder
        cls.user_1002 = AuthUtils.create_user(username="Jean Luc Picard")
        AuthUtils.add_main_character_2(
            user=cls.user_1002,
            name="Jean Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="United Federation of Planets",
            corp_ticker="UFP",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        permission = AuthUtils.get_permission_by_name(
            perm="fleetfinder.access_fleetfinder"
        )
        cls.user_1002 = AuthUtils.add_permissions_to_user(
            perms=[permission],
            user=cls.user_1002,
        )

    def test_has_no_access(self):
        """
        Test that a user without access gets a 403

        :return:
        """

        # given
        self.client.force_login(user=self.user_1001)

        # when
        res = self.client.get(path=reverse(viewname="fleetfinder:dashboard"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.FORBIDDEN)

    def test_has_access(self):
        """
        Test that a user with access gets to see it

        :return:
        """

        # given
        self.client.force_login(user=self.user_1002)

        # when
        res = self.client.get(path=reverse(viewname="fleetfinder:dashboard"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)
