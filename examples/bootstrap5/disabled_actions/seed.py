from django.contrib.auth import get_user_model
from project.seeding import grant_model_perms

from disabled_actions.models import Ticket

TICKETS = [("Reset the VPN token", False), ("Quarterly audit report", True), ("Replace the coffee machine", False)]


def seed():
    # alice and bob may do everything: what greys out or disappears for them is state, not permission.
    # charlie may only view and shows what a missing permission does. grant_model_perms only adds grants, so
    # "view only" holds for the standard demo database, where charlie has no other grant on Ticket.
    user_model = get_user_model()
    for username in ("alice", "bob"):
        grant_model_perms(user_model.objects.get(username=username), Ticket)
    grant_model_perms(user_model.objects.get(username="charlie"), Ticket, actions=("view",))

    for title, locked in TICKETS:
        Ticket.objects.get_or_create(title=title, defaults={"locked": locked})
