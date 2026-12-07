"""Static demo data. All people and addresses are fictional (@helpdesk.test)."""

from typing import NamedTuple

# (email, full name, role, password, is_active)
USERS = [
    ("admin@helpdesk.test", "Admin User", "admin", "Admin@123", True),
    ("agent1@helpdesk.test", "Agent One", "agent", "Agent@123", True),
    ("agent2@helpdesk.test", "Agent Two", "agent", "Agent@123", True),
    ("customer@helpdesk.test", "Casey Customer", "customer", "Customer@123", True),
    ("customer2@helpdesk.test", "Jordan Customer", "customer", "Customer@123", True),
    ("customer3@helpdesk.test", "Riley Customer", "customer", "Customer@123", True),
    ("inactive@helpdesk.test", "Inactive Customer", "customer", "Customer@123", False),
]

# Extra people added by `--showcase`.
SHOWCASE_AGENTS = [
    ("agent3@helpdesk.test", "Agent Three"),
    ("agent4@helpdesk.test", "Agent Four"),
]
SHOWCASE_CUSTOMER_NAMES = ["Four", "Five", "Six", "Seven", "Eight", "Nine"]

CATEGORIES = [
    ("Hardware", "Laptops, monitors, printers and peripherals"),
    ("Software", "Applications, licences and installs"),
    ("Network", "Wi-Fi, VPN and connectivity"),
    ("Access & Accounts", "Logins, passwords and permissions"),
    ("Email", "Mailboxes, calendars and distribution lists"),
    ("Other", "Anything else"),
]


class TicketSeed(NamedTuple):
    title: str
    category: str
    priority: str
    status: str
    days: int  # created_at = now - days - hours
    hours: int
    requester: str  # c1, c2 or c3
    assignee: str  # a1, a2 or "-" for none
    description: str


def _t(*args) -> TicketSeed:
    return TicketSeed(*args)


TICKETS: list[TicketSeed] = [
    _t("Laptop will not power on after Windows update", "Hardware", "high", "resolved", 29, 2, "c1", "a1",
       "My laptop shows the logo and then a black screen since last night's update. The charger light is on."),
    _t("Cannot connect to office VPN from home", "Network", "urgent", "closed", 28, 5, "c2", "a2",
       "The VPN client says the connection timed out. I need it to reach the shared servers today."),
    _t("Outlook keeps asking for password", "Email", "medium", "closed", 27, 3, "c1", "a1",
       "Outlook shows a password prompt every few minutes even after I tick the remember box."),
    _t("Request access to shared Finance drive", "Access & Accounts", "low", "closed", 26, 6, "c3", "a2",
       "I have moved to the finance team and need read access to the shared Finance drive."),
    _t("Printer on 3rd floor shows paper jam error", "Hardware", "low", "resolved", 25, 1, "c2", "a1",
       "The printer reports a paper jam but there is no paper stuck in any tray that I can see."),
    _t("Excel crashes when opening large workbook", "Software", "medium", "closed", 24, 4, "c1", "a2",
       "Excel closes without warning when I open the monthly report workbook, which is about 80 MB."),
    _t("Wi-Fi drops every few minutes in meeting room B", "Network", "high", "closed", 23, 2, "c3", "a1",
       "During video calls in meeting room B the Wi-Fi disconnects and reconnects repeatedly."),
    _t("New starter needs laptop and accounts set up", "Access & Accounts", "medium", "resolved", 22, 7, "c2", "a2",
       "A new colleague starts on Monday and needs a laptop, a login and access to the team folders."),
    _t("Teams camera not detected", "Software", "low", "closed", 21, 3, "c1", "a1",
       "Teams says no camera was found, although the camera works in the Windows camera app."),
    _t("Password reset for locked account", "Access & Accounts", "urgent", "closed", 20, 8, "c3", "a2",
       "My account got locked after several failed sign-ins and I cannot start work."),
    _t("Second monitor flickering", "Hardware", "low", "resolved", 19, 2, "c1", "a1",
       "The second monitor flickers every few seconds. Changing the cable did not help."),
    _t("Shared mailbox not showing in Outlook", "Email", "medium", "closed", 18, 5, "c2", "a2",
       "The support shared mailbox disappeared from my Outlook folder list this morning."),
    _t("Install Python 3.13 on developer workstation", "Software", "low", "resolved", 17, 1, "c3", "a1",
       "Please install Python 3.13 on my workstation. I do not have rights to install it myself."),
    _t("Slow internet on the whole second floor", "Network", "high", "resolved", 16, 4, "c1", "a2",
       "Everyone on the second floor reports very slow web pages and downloads since Monday."),
    _t("Phishing email reported by staff", "Email", "urgent", "closed", 15, 3, "c2", "a1",
       "Several people received an email asking them to confirm their password through a strange link."),
    _t("Keyboard keys sticking", "Hardware", "low", "open", 14, 6, "c3", "-",
       "Some keys on my keyboard stick after a spill. A replacement keyboard would be great."),
    _t("Adobe Acrobat licence expired", "Software", "medium", "in_progress", 13, 2, "c1", "a2",
       "Acrobat says my licence has expired and I can no longer edit PDF files."),
    _t("MFA codes not arriving by SMS", "Access & Accounts", "high", "resolved", 12, 5, "c2", "a1",
       "I do not receive the text message codes when signing in, so I am locked out of my apps."),
    _t("Calendar invites arrive with wrong time zone", "Email", "low", "closed", 11, 3, "c1", "a2",
       "Meeting invites from another office show up one hour off in my calendar."),
    _t("Docking station not charging laptop", "Hardware", "medium", "in_progress", 10, 1, "c3", "a1",
       "The docking station drives my screens but the laptop battery does not charge when docked."),
    _t("Cannot map network drive S:", "Network", "medium", "resolved", 9, 4, "c2", "a2",
       "Mapping the S: drive fails with an error that the network path was not found."),
    _t("Request admin rights to install software", "Access & Accounts", "low", "open", 9, 2, "c1", "-",
       "I need temporary admin rights to install a plugin for my design tool."),
    _t("Antivirus blocking internal reporting tool", "Software", "high", "in_progress", 8, 3, "c3", "a2",
       "The antivirus quarantines our internal reporting tool each time it starts."),
    _t("Email attachments over 10 MB bounce", "Email", "medium", "resolved", 7, 6, "c1", "a1",
       "Emails with larger attachments come back as undeliverable. Is there a size limit?"),
    _t("Conference room display has no signal", "Hardware", "high", "open", 6, 2, "c2", "a1",
       "The display in the main conference room shows no signal from the HDMI cable."),
    _t("ERP client shows certificate error", "Software", "urgent", "resolved", 6, 1, "c3", "a2",
       "The ERP client refuses to start and shows a certificate warning for the company server."),
    _t("Guest Wi-Fi password needed for visitors", "Network", "low", "closed", 5, 5, "c1", "a1",
       "We have visitors next week and need the guest Wi-Fi details for them."),
    _t("Shared drive permissions wrong after reorg", "Access & Accounts", "medium", "open", 5, 3, "c2", "-",
       "After the team reorganisation some people can no longer open the shared project folder."),
    _t("Laptop battery drains within an hour", "Hardware", "medium", "in_progress", 4, 4, "c1", "a1",
       "My laptop battery goes from full to empty in about an hour with light use."),
    _t("Browser redirects to unknown search page", "Software", "high", "resolved", 4, 2, "c2", "a2",
       "My browser keeps opening an unknown search site and I did not install anything new."),
    _t("Out-of-office reply not working", "Email", "low", "open", 3, 6, "c3", "-",
       "I switched on my out-of-office message but senders do not receive any reply."),
    _t("VPN disconnects after 30 minutes", "Network", "urgent", "in_progress", 3, 1, "c1", "a2",
       "The VPN drops exactly every 30 minutes and I have to sign in again."),
    _t("Headset microphone not working in Teams", "Hardware", "low", "in_progress", 2, 3, "c2", "a1",
       "Colleagues cannot hear me on Teams calls, although the headset works on my phone."),
    _t("Cannot sign in to HR portal", "Access & Accounts", "high", "resolved", 2, 5, "c1", "a1",
       "The HR portal says my account is not recognised when I try to book leave."),
    _t("Request new mobile phone for field engineer", "Other", "medium", "open", 2, 2, "c3", "-",
       "A field engineer's phone is cracked and cannot hold a charge. Please arrange a replacement."),
    _t("Database backup job failed overnight", "Software", "urgent", "in_progress", 1, 2, "c2", "a2",
       "The nightly backup job reported a failure and no backup file exists for last night."),
    _t("Distribution list missing new team members", "Email", "medium", "in_progress", 0, 20, "c3", "a1",
       "Three new joiners are not receiving emails sent to the team distribution list."),
    _t("Projector remote missing from room 4", "Other", "low", "open", 0, 6, "c1", "-",
       "The remote control for the projector in room 4 has gone missing."),
    _t("Server room temperature alert", "Network", "urgent", "open", 0, 2, "c2", "-",
       "The monitoring system raised a high temperature alert for the server room."),
    _t("Software request: Visual Studio Code", "Software", "low", "open", 0, 1, "c1", "-",
       "Please install Visual Studio Code on my machine for editing configuration files."),
]  # fmt: skip

PICKUP_MESSAGES = [
    "Thanks for reporting this, I'm looking into it now.",
    "Thanks, I have picked this up and will start investigating.",
    "I can see the problem on our side and I'm working on it.",
    "Got it. I'm checking a few things and will update you shortly.",
    "Thanks for the details. I'm starting work on this now.",
    "Picked up. I'll keep you posted as I make progress.",
]

INTERNAL_NOTES = [
    "Internal: checked the logs, looks like an expired certificate.",
    "Internal: same symptoms as a previous ticket, reusing that fix.",
    "Internal: waiting on the vendor, nothing the user needs to do yet.",
    "Internal: reproduced on a test machine, so it is not user error.",
    "Internal: needs a follow-up check after the next patch window.",
    "Internal: low risk change, no approval required.",
]

RESOLUTION_MESSAGES = [
    "This is fixed now. Please let us know if it happens again.",
    "We applied a fix. Could you confirm it works on your side?",
    "The issue has been resolved. Restarting your device may help the change apply.",
    "I have made the change you asked for. Please check and reply if anything is missing.",
    "All sorted. I'll leave this resolved for a day in case you need anything else.",
    "The root cause is fixed. Thanks for your patience.",
]

FOLLOW_UP_MESSAGES = [
    "Any update on this? It is blocking my work.",
    "Just checking whether anyone has had a chance to look at this.",
    "This is still happening. Is there anything I can try meanwhile?",
    "Could someone take a look today please?",
    "Adding that the problem is now affecting my colleagues too.",
    "Following up, as I have not heard anything yet.",
]

THANKS_MESSAGES = [
    "Thanks, that fixed it.",
    "Works perfectly now, thank you.",
    "Confirmed, all good. Thanks for the quick help.",
    "Thank you, the issue is gone.",
    "Great, everything is back to normal.",
    "Thanks for sorting this out.",
]
