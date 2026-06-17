from django.db import models

class User(models.Model):
    user_id = models.AutoField(primary_key=True, db_column='UserID')
    name = models.CharField(max_length=255, db_column='Name')
    first_name = models.CharField(max_length=255, db_column='First_Name')
    last_name = models.CharField(max_length=255, db_column='Last_Name')
    email = models.CharField(max_length=255, db_column='Email')
    birth_date = models.DateField(null=True, blank=True, db_column='BirthDate')
    password = models.CharField(max_length=255, db_column='Password')
    role_id = models.IntegerField(null=True, blank=True, db_column='RoleID')
    nationality_id = models.IntegerField(null=True, blank=True, db_column='NationalityID')

    class Meta:
        managed = False
        db_table = 'USER'

class Governorate(models.Model):
    governorate_id = models.AutoField(primary_key=True, db_column='GovernorateID')
    name = models.CharField(max_length=255, db_column='GovernorateName')

    class Meta:
        managed = False
        db_table = 'GOVERNORATE'

class Area(models.Model):
    area_id = models.AutoField(primary_key=True, db_column='AreaID')
    name = models.CharField(max_length=255, db_column='Name')
    governorate = models.ForeignKey(Governorate, models.DO_NOTHING, db_column='GovernorateID', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'AREA'

class Location(models.Model):
    location_id = models.AutoField(primary_key=True, db_column='LocationID')
    area = models.ForeignKey(Area, models.DO_NOTHING, db_column='AreaID', null=True, blank=True)
    latitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True, db_column='Latitude')
    longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True, db_column='Longitude')
    address = models.TextField(null=True, blank=True, db_column='Address')
    map_link = models.TextField(null=True, blank=True, db_column='MapLink')

    class Meta:
        managed = False
        db_table = 'LOCATION'

class Category(models.Model):
    category_id = models.AutoField(primary_key=True, db_column='CategoryID')
    name = models.CharField(max_length=100, db_column='Name')

    class Meta:
        managed = False
        db_table = 'CATEGORY'

class Place(models.Model):
    place_id = models.AutoField(primary_key=True, db_column='PlaceID')
    name = models.CharField(max_length=255, db_column='Name')
    location = models.ForeignKey(Location, models.DO_NOTHING, db_column='LocationID', null=True, blank=True)
    description = models.TextField(null=True, blank=True, db_column='Description')
    short_description = models.TextField(null=True, blank=True, db_column='ShortDescription')
    opening_hours = models.CharField(max_length=255, null=True, blank=True, db_column='OpeningHours')
    website = models.CharField(max_length=255, null=True, blank=True, db_column='Website')
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, db_column='AverageRating')
    total_reviews = models.IntegerField(null=True, blank=True, db_column='TotalReviews')
    opening_time = models.TimeField(null=True, blank=True, db_column='opening_time')
    closing_time = models.TimeField(null=True, blank=True, db_column='closing_time')
    duration = models.IntegerField(null=True, blank=True, db_column='duration')

    class Meta:
        managed = False
        db_table = 'PLACE'

class PlaceCategory(models.Model):
    place_category_id = models.AutoField(primary_key=True, db_column='PlaceCategoryID')
    place = models.ForeignKey(Place, models.DO_NOTHING, db_column='PlaceID', null=True, blank=True)
    category = models.ForeignKey(Category, models.DO_NOTHING, db_column='CategoryID', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'PLACE_CATEGORY'

class UserInterest(models.Model):
    user_interest_id = models.AutoField(primary_key=True, db_column='UserInterestID')
    user = models.ForeignKey(User, models.DO_NOTHING, db_column='UserID')
    category = models.ForeignKey(Category, models.DO_NOTHING, db_column='CategoryID')

    class Meta:
        managed = False
        db_table = 'USER_INTEREST'

class TicketPlace(models.Model):
    ticket_id = models.AutoField(primary_key=True, db_column='TicketID')
    place = models.ForeignKey(Place, models.DO_NOTHING, db_column='PlaceID', null=True, blank=True)
    ticket_category_id = models.IntegerField(null=True, blank=True, db_column='TicketCategoryID')
    price_egp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column='Price')
    currency = models.CharField(max_length=10, null=True, blank=True, default='USD', db_column='Currency')

    class Meta:
        managed = False
        db_table = 'TICKET_PLACE'


# New Managed Tables
class Journey(models.Model):
    journey_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    selected_governorate = models.ForeignKey(Governorate, on_delete=models.PROTECT)
    budget_egp = models.DecimalField(max_digits=10, decimal_places=2)
    places_per_day = models.IntegerField()
    interest_1_category = models.ForeignKey(Category, related_name='journey_interest_1', on_delete=models.PROTECT)
    interest_2_category = models.ForeignKey(Category, related_name='journey_interest_2', on_delete=models.SET_NULL, null=True, blank=True)
    interest_3_category = models.ForeignKey(Category, related_name='journey_interest_3', on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=50, default='validated')
    validation_errors = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'journey'

class JourneyDay(models.Model):
    journey_day_id = models.AutoField(primary_key=True)
    journey = models.ForeignKey(Journey, on_delete=models.CASCADE, related_name='days')
    day_number = models.IntegerField()
    date = models.DateField()

    class Meta:
        db_table = 'journey_day'
        unique_together = ('journey', 'day_number')

class JourneyPlace(models.Model):
    journey_place_id = models.AutoField(primary_key=True)
    journey_day = models.ForeignKey(JourneyDay, on_delete=models.CASCADE, related_name='places')
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    position = models.IntegerField()

    class Meta:
        db_table = 'journey_place'
        unique_together = ('journey_day', 'position')
