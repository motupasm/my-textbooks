from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError

from circulation.serializers import (
    IssueTextbookSerializer,
    ReturnTextbookSerializer,
)

from circulation.services import (
    issue_textbook,
    return_textbook,
)
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes

from .serializers import IssueTextbookSerializer, ReturnTextbookSerializer


class IssueTextbookView(APIView):

    @extend_schema(
    request=IssueTextbookSerializer,
    responses={201: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        serializer = IssueTextbookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            borrowing = issue_textbook(
                **serializer.validated_data,
                issued_by=request.user,
            )
        except ValidationError as error:
            raise DRFValidationError(
                {"detail": error.messages}
            )

        return Response(
            {
                "message": "Textbook issued successfully.",
                "borrowing_id": str(borrowing.pk),
                "due_date": borrowing.due_date,
            },
            status=status.HTTP_201_CREATED,
        )


class ReturnTextbookView(APIView):
    
    @extend_schema(
    request=ReturnTextbookSerializer,
    responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        serializer = ReturnTextbookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            return_event = return_textbook(
                **serializer.validated_data,
                received_by=request.user,
            )
        except ValidationError as error:
            raise DRFValidationError(
                {"detail": error.messages}
            )

        return Response(
            {
                "message": "Textbook returned successfully.",
                "borrowing_id": str(return_event.borrowing_id),
                "returned_at": return_event.returned_at,
            },
            status=status.HTTP_200_OK,
        )