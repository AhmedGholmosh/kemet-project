from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from datetime import date


# ─────────────────────────────────────────────
# GEOGRAPHICAL TABLES
# ─────────────────────────────────────────────

class Governorate(models.Model):
    GovernorateID   = models.AutoField(primary_key=True, db_column='GovernorateID')
    GovernorateName = models.CharField(max_length=255, db_column='GovernorateName')

    class Meta:
        managed  = False
        db_table = 'GOVERNORATE'

    def __str__(self):
        return self.GovernorateName


class Area(models.Model):
    AreaID      = models.AutoField(primary_key=True, db_column='AreaID')
    Name        = models.CharField(max_length=255, db_column='Name')
    Governorate = models.ForeignKey(Governorate, on_delete=models.PROTECT, db_column='GovernorateID')

    class Meta:
        managed  = False
        db_table = 'AREA'

    def __str__(self):
        return self.Name


class Location(models.Model):
    LocationID = models.AutoField(primary_key=True, db_column='LocationID')
    Area       = models.ForeignKey(Area, on_delete=models.PROTECT, db_column='AreaID')
    # precision updated: decimal(9,6) → decimal(11,8) to match DB
    Latitude   = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True, db_column='Latitude')
    Longitude  = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True, db_column='Longitude')
    Address    = models.TextField(null=True, blank=True, db_column='Address')
    MapLink    = models.TextField(null=True, blank=True, db_column='MapLink')

    class Meta:
        managed  = False
        db_table = 'LOCATION'

    def __str__(self):
        return f"Location {self.LocationID} — {self.Address or 'No address'}"


# ─────────────────────────────────────────────
# CORE ENTITIES
# ─────────────────────────────────────────────

class Category(models.Model):
    CategoryID = models.AutoField(primary_key=True, db_column='CategoryID')
    Name       = models.CharField(max_length=100, db_column='Name')

    class Meta:
        managed  = False
        db_table = 'CATEGORY'

    def __str__(self):
        return self.Name


class Place(models.Model):
    PlaceID          = models.AutoField(primary_key=True, db_column='PlaceID')
    Name             = models.CharField(max_length=255, db_column='Name')
    Location         = models.ForeignKey(Location, on_delete=models.PROTECT, db_column='LocationID')
    Description      = models.TextField(null=True, blank=True, db_column='Description')
    ShortDescription = models.TextField(null=True, blank=True, db_column='ShortDescription')
    OpeningHours     = models.CharField(max_length=255, null=True, blank=True, db_column='OpeningHours')
    Website          = models.CharField(max_length=255, null=True, blank=True, db_column='Website')
    AverageRating    = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, db_column='AverageRating')
    TotalReviews     = models.IntegerField(default=0, db_column='TotalReviews')
    # new columns added to PLACE
    opening_time     = models.TimeField(null=True, blank=True, db_column='opening_time')
    closing_time     = models.TimeField(null=True, blank=True, db_column='closing_time')
    duration         = models.IntegerField(null=True, blank=True, db_column='duration')

    class Meta:
        managed  = False
        db_table = 'PLACE'

    def __str__(self):
        return self.Name


class Event(models.Model):
    EventID       = models.AutoField(primary_key=True, db_column='EventID')
    Name          = models.CharField(max_length=255, db_column='Name')
    EventType     = models.CharField(max_length=100, null=True, blank=True, db_column='EventType')
    StartDate     = models.DateField(null=True, blank=True, db_column='StartDate')
    StartTime     = models.TimeField(null=True, blank=True, db_column='StartTime')
    Location      = models.ForeignKey(Location, on_delete=models.PROTECT, db_column='LocationID')
    Description      = models.TextField(null=True, blank=True, db_column='Description')
    ShortDescription = models.TextField(null=True, blank=True, db_column='ShortDescription')
    AverageRating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, db_column='AverageRating')
    TotalReviews  = models.IntegerField(default=0, db_column='TotalReviews')

    class Meta:
        managed  = False
        db_table = 'EVENT'

    def __str__(self):
        return self.Name


# ─────────────────────────────────────────────
# USER TABLES
# ─────────────────────────────────────────────

class Role(models.Model):
    RoleID   = models.AutoField(primary_key=True, db_column='RoleID')
    RoleName = models.CharField(max_length=50, db_column='RoleName')

    class Meta:
        managed  = False
        db_table = 'ROLE'

    def __str__(self):
        return self.RoleName


class Nationality(models.Model):
    NationalityID    = models.AutoField(primary_key=True, db_column='NationalityID')
    Nationality_Name = models.CharField(max_length=100, db_column='Nationality_Name')

    class Meta:
        managed  = False
        db_table = 'NATIONALITIES'

    def __str__(self):
        return self.Nationality_Name


class User(models.Model):
    UserID      = models.AutoField(primary_key=True, db_column='UserID')
    Username    = models.CharField(max_length=150, unique=True, db_column='Name')
    First_Name  = models.CharField(max_length=255, db_column='First_Name')
    Last_Name   = models.CharField(max_length=255, db_column='Last_Name')
    Email       = models.EmailField(max_length=255, unique=True, db_column='Email')
    BirthDate   = models.DateField(null=True, blank=True, db_column='BirthDate')
    Nationality = models.ForeignKey(
        Nationality,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        db_column='NationalityID',
    )
    Password    = models.CharField(max_length=255, db_column='Password')
    Role        = models.ForeignKey(Role, on_delete=models.PROTECT, db_column='RoleID', default=2)

    class Meta:
        managed  = False
        db_table = '`USER`'

    def __str__(self):
        return self.Email

    def set_password(self, raw_password: str):
        self.Password = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.Password)

    @property
    def age(self) -> int | None:
        if not self.BirthDate:
            return None
        today = date.today()
        return today.year - self.BirthDate.year - (
            (today.month, today.day) < (self.BirthDate.month, self.BirthDate.day)
        )


# ─────────────────────────────────────────────
# INTERACTION TABLES
# ─────────────────────────────────────────────

class PlaceReview(models.Model):
    ReviewID = models.AutoField(primary_key=True, db_column='ReviewID')
    User     = models.ForeignKey(User,  on_delete=models.CASCADE, db_column='UserID')
    Place    = models.ForeignKey(Place, on_delete=models.CASCADE, db_column='PlaceID')
    # renamed to lowercase + type changed tinyint → SmallIntegerField
    rating   = models.SmallIntegerField(db_column='rating')

    class Meta:
        managed  = False
        db_table = 'PLACE_REVIEW'

    def __str__(self):
        return f"PlaceReview {self.ReviewID} — Rating {self.rating}"


class EventReview(models.Model):
    ReviewID = models.AutoField(primary_key=True, db_column='ReviewID')
    User     = models.ForeignKey(User,  on_delete=models.CASCADE, db_column='UserID')
    Event    = models.ForeignKey(Event, on_delete=models.CASCADE, db_column='EventID')
    # renamed to lowercase + type changed tinyint → SmallIntegerField
    rating   = models.SmallIntegerField(db_column='rating')

    class Meta:
        managed  = False
        db_table = 'EVENT_REVIEW'

    def __str__(self):
        return f"EventReview {self.ReviewID} — Rating {self.rating}"


class Favorite(models.Model):
    FavoriteID = models.AutoField(primary_key=True, db_column='FavoriteID')
    User       = models.ForeignKey('User',  on_delete=models.CASCADE, null=True, blank=True, db_column='UserID')
    Place      = models.ForeignKey('Place', on_delete=models.CASCADE, null=True, blank=True, db_column='PlaceID')
    Event      = models.ForeignKey('Event', on_delete=models.CASCADE, null=True, blank=True, db_column='EventID')

    class Meta:
        managed  = False
        db_table = 'FAVORITE'

    def __str__(self):
        return f"Favorite {self.FavoriteID}"


class WishList(models.Model):
    ListID = models.AutoField(primary_key=True, db_column='ListID')
    User   = models.ForeignKey(User,  on_delete=models.CASCADE, null=True, blank=True, db_column='UserID')
    Place  = models.ForeignKey(Place, on_delete=models.CASCADE, null=True, blank=True, db_column='PlaceID')
    Event  = models.ForeignKey(Event, on_delete=models.CASCADE, null=True, blank=True, db_column='EventID')

    class Meta:
        managed  = False
        db_table = 'WISH_LIST'

    def __str__(self):
        return f"WishList {self.ListID} — User {self.User_id}"


class UserClicks(models.Model):
    ClickID   = models.AutoField(primary_key=True, db_column='ClickID')
    User      = models.ForeignKey(User,     on_delete=models.CASCADE, null=True, blank=True, db_column='UserID')
    Category  = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True, db_column='CategoryID')
    ClickTime = models.DateTimeField(auto_now_add=True, db_column='ClickTime')

    class Meta:
        managed  = False
        db_table = 'USER_CLICKS'

    def __str__(self):
        return f"Click {self.ClickID} — User {self.User_id} → Category {self.Category_id}"


# ─────────────────────────────────────────────
# TICKETING TABLES
# ─────────────────────────────────────────────

class TicketType(models.Model):
    TicketTypeID = models.AutoField(primary_key=True, db_column='TicketTypeID')
    Name         = models.CharField(max_length=100, db_column='Name')

    class Meta:
        managed  = False
        db_table = 'TICKET_TYPE'

    def __str__(self):
        return self.Name


class TicketCategory(models.Model):
    TicketCategoryID = models.AutoField(primary_key=True, db_column='TicketCategoryID')
    TicketType       = models.ForeignKey(TicketType, on_delete=models.PROTECT, db_column='TicketTypeID')
    Name             = models.CharField(max_length=100, db_column='Name')

    class Meta:
        managed  = False
        db_table = 'TICKET_CATEGORY'

    def __str__(self):
        return self.Name


class TicketPlace(models.Model):
    TicketID       = models.AutoField(primary_key=True, db_column='TicketID')
    Place          = models.ForeignKey(Place,          on_delete=models.CASCADE, db_column='PlaceID')
    TicketCategory = models.ForeignKey(TicketCategory, on_delete=models.PROTECT, db_column='TicketCategoryID')
    Price          = models.DecimalField(max_digits=10, decimal_places=2, db_column='Price')
    # default corrected: 'EGP' → 'USD' to match DB
    Currency       = models.CharField(max_length=10, default='USD', db_column='Currency')

    class Meta:
        managed  = False
        db_table = 'TICKET_PLACE'

    def __str__(self):
        return f"TicketPlace {self.TicketID} — {self.Price} {self.Currency}"


class TicketEvent(models.Model):
    TicketID       = models.AutoField(primary_key=True, db_column='TicketID')
    Event          = models.ForeignKey(Event,          on_delete=models.CASCADE, db_column='EventID')
    TicketCategory = models.ForeignKey(TicketCategory, on_delete=models.PROTECT, db_column='TicketCategoryID')
    Price          = models.DecimalField(max_digits=10, decimal_places=2, db_column='Price')
    # default corrected: 'EGP' → 'USD' to match DB
    Currency       = models.CharField(max_length=10, default='USD', db_column='Currency')

    class Meta:
        managed  = False
        db_table = 'TICKET_EVENT'

    def __str__(self):
        return f"TicketEvent {self.TicketID} — {self.Price} {self.Currency}"


# ─────────────────────────────────────────────
# JUNCTION TABLES
# ─────────────────────────────────────────────

class PlaceCategory(models.Model):
    PlaceCategoryID = models.AutoField(primary_key=True, db_column='PlaceCategoryID')
    Place           = models.ForeignKey(Place,    on_delete=models.CASCADE, db_column='PlaceID')
    Category        = models.ForeignKey(Category, on_delete=models.CASCADE, db_column='CategoryID')

    class Meta:
        managed         = False
        db_table        = 'PLACE_CATEGORY'
        unique_together = ('Place', 'Category')

    def __str__(self):
        return f"{self.Place.Name} → {self.Category.Name}"


class EventCategory(models.Model):
    Event_CategoryID = models.AutoField(primary_key=True, db_column='Event_CategoryID')
    Event            = models.ForeignKey(Event,    on_delete=models.CASCADE, db_column='EventID')
    Category         = models.ForeignKey(Category, on_delete=models.CASCADE, db_column='CategoryID')

    class Meta:
        managed         = False
        db_table        = 'EVENT_CATEGORY'
        unique_together = ('Event', 'Category')

    def __str__(self):
        return f"{self.Event.Name} → {self.Category.Name}"


class UserInterest(models.Model):
    UserInterestID = models.AutoField(primary_key=True, db_column='UserInterestID')
    User           = models.ForeignKey(User,     on_delete=models.CASCADE, db_column='UserID')
    Category       = models.ForeignKey(Category, on_delete=models.CASCADE, db_column='CategoryID')

    class Meta:
        managed         = False
        db_table        = 'USER_INTEREST'
        unique_together = ('User', 'Category')

    def __str__(self):
        return f"User({self.User_id}) → {self.Category.Name}"


# ─────────────────────────────────────────────
# PHOTO TABLES
# ─────────────────────────────────────────────

class PhotoPlace(models.Model):
    ImageID  = models.AutoField(primary_key=True, db_column='ImageID')
    Place    = models.ForeignKey(Place, on_delete=models.CASCADE, db_column='PlaceID')
    ImageURL = models.TextField(db_column='ImageURL')

    class Meta:
        managed  = False
        db_table = 'PHOTO_PLACE'

    def __str__(self):
        return f"Photo {self.ImageID} — Place {self.Place_id}"


class PhotoEvent(models.Model):
    ImageID  = models.AutoField(primary_key=True, db_column='ImageID')
    Event    = models.ForeignKey(Event, on_delete=models.CASCADE, db_column='EventID')
    ImageURL = models.TextField(db_column='ImageURL')

    class Meta:
        managed  = False
        db_table = 'PHOTO_EVENT'

    def __str__(self):
        return f"Photo {self.ImageID} — Event {self.Event_id}"
