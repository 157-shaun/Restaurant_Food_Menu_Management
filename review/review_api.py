from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404

from review.models import Review
from review.serializers import ReviewSerializer


# View all reviews and add a review
class ReviewListCreateView(APIView):

    permission_classes = [AllowAny]

    # Guests, users and admins can view all reviews
    def get(self, request):
        reviews = Review.objects.select_related(
            'user', 'food'
        ).order_by('-created_at')

        serializer = ReviewSerializer(reviews, many=True)

        return Response(serializer.data)

    # Only normal logged-in users can add reviews
    def post(self, request):

        if not request.user.is_authenticated:
            return Response(
                {"message": "Please login to add a review."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if request.user.is_superuser:
            return Response(
                {"message": "Admins cannot add reviews."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ReviewSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Edit and delete reviews
class ReviewDetailView(APIView):

    permission_classes = [AllowAny]

    # Edit a review
    def put(self, request, review_id):
        return self.update_review(request, review_id)

    def patch(self, request, review_id):
        return self.update_review(request, review_id, partial=True)

    def update_review(self, request, review_id, partial=False):

        if not request.user.is_authenticated:
            return Response(
                {"message": "Please login first."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if request.user.is_superuser:
            return Response(
                {"message": "Admins cannot edit reviews."},
                status=status.HTTP_403_FORBIDDEN
            )

        review = get_object_or_404(
            Review,
            id=review_id
        )

        if review.user != request.user:
            return Response(
                {"message": "You can only edit your own reviews."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ReviewSerializer(
            review,
            data=request.data,
            partial=partial
        )

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # Delete a review
    def delete(self, request, review_id):

        if not request.user.is_authenticated:
            return Response(
                {"message": "Please login first."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        review = get_object_or_404(
            Review,
            id=review_id
        )

        # Admin can delete any review
        if request.user.is_superuser:
            review.delete()

            return Response(
                {"message": "Review deleted successfully by admin."},
                status=status.HTTP_200_OK
            )

        # Normal users can delete only their own reviews
        if review.user != request.user:
            return Response(
                {"message": "You can only delete your own reviews."},
                status=status.HTTP_403_FORBIDDEN
            )

        review.delete()

        return Response(
            {"message": "Review deleted successfully."},
            status=status.HTTP_200_OK
        )