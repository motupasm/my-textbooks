from django.urls import path

from circulation.views import (
    IssueTextbookView,
    ReturnTextbookView,
)

urlpatterns = [
    path("issue/", IssueTextbookView.as_view(), name="issue-textbook"),
    path("return/", ReturnTextbookView.as_view(), name="return-textbook"),
]