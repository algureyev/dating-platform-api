import django_filters
from .models import User

class UserFilter(django_filters.FilterSet):
    gender = django_filters.ChoiceFilter(choices=User.GENDER_CHOICES)
    age_min = django_filters.NumberFilter(field_name='age', lookup_expr='gte')
    age_max = django_filters.NumberFilter(field_name='age', lookup_expr='lte')
    city = django_filters.CharFilter(field_name='city', lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=User.STATUS_CHOICES)

    class Meta:
        model = User
        fields = ['gender', 'city', 'status']