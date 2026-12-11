
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated


from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes

from .serializers import LoginSerializer


class LoginView(APIView):

    authentication_classes = []
    permission_classes = []

    @extend_schema(
        request=LoginSerializer,
        responses={200: OpenApiTypes.OBJECT}
    )
    def post(self, request):
        serializer = LoginSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        token, created = Token.objects.get_or_create(
            user=user
        )

        return Response(
            {
                "token": token.key,
                "user_id": user.id,
                "username": user.username,
            },
            status=status.HTTP_200_OK
        )

class ProtectedTestView(APIView):
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        responses={200: OpenApiTypes.OBJECT}
    )
    def get(self, request):
        return Response({
            "message": "You are authenticated.",
            "username": request.user.username
        })
        
class LogoutView(APIView):

    @extend_schema(
        request=None,
        responses={200: OpenApiTypes.OBJECT}
    )
    def post(self, request):
        request.user.auth_token.delete()

        return Response(
            {"message": "Successfully logged out."},
            status=status.HTTP_200_OK
        )