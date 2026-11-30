import re
from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage


class NotificationsPage(BaseDummyPayPage):

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Notifications title
    @property
    def notifications_title(self) -> Locator:
        return self.page_heading("Notifications")

    # The 'Mark all as read' button
    @property
    def mark_all_read_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Mark all as read")

    # The 'All' filter option
    @property
    def all_radio(self) -> Locator:
        return self.main_area.get_by_role("radio", name="All")

    # The 'Unread' filter option
    @property
    def unread_radio(self) -> Locator:
        return self.main_area.get_by_role("radio", name="Unread")

    # All the notifications in the list
    @property
    def notifications(self) -> Locator:
        return self.main_area.get_by_role("listitem")

    # The text shown when there are no unread notifications
    @property
    def all_caught_up_text(self) -> Locator:
        return self.main_area.get_by_text("You're all caught up")

    # The 'Mark read' buttons of the notifications
    @property
    def mark_read_btns(self) -> Locator:
        # the "Mark read" button inside each unread notification (not "Mark all as read")
        return self.notifications.get_by_role("button", name=re.compile(r"^Mark( as)? read$"))


    # ---------- Actions ----------

    # Show all notifications
    def show_all(self) -> None:
        self.all_radio.click()

    # Show only unread notifications
    def show_unread(self) -> None:
        self.unread_radio.click()

    # Click 'Mark all as read'
    def click_mark_all_read(self) -> None:
        self.mark_all_read_btn.click()
    
    # Click 'Mark read' on the first unread notification
    def mark_first_as_read(self) -> None:
        self.mark_read_btns.first.click()
