from django.contrib import admin
from django.db import connection
from django.http import HttpResponse
from django.contrib.admin.models import LogEntry
from .models import (
    Governorate, Area, Location,
    Category, Place, Event,
    Role, User,
    Nationality,
    PlaceReview, EventReview, Favorite,
    TicketType, TicketCategory, TicketPlace, TicketEvent,
    PlaceCategory, EventCategory, UserInterest,
    PhotoPlace, PhotoEvent, WishList,
    UserClicks,
)


# ─────────────────────────────────────────────
# GEOGRAPHICAL
# ─────────────────────────────────────────────

@admin.register(Governorate)
class GovernorateAdmin(admin.ModelAdmin):
    list_display  = ('GovernorateID', 'GovernorateName')
    search_fields = ('GovernorateName',)


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display  = ('AreaID', 'Name', 'Governorate')
    search_fields = ('Name',)
    list_filter   = ('Governorate',)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display  = ('LocationID', 'Address', 'Area', 'Latitude', 'Longitude')
    search_fields = ('Address',)
    list_filter   = ('Area',)


# ─────────────────────────────────────────────
# CORE ENTITIES
# ─────────────────────────────────────────────

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('CategoryID', 'Name')
    search_fields = ('Name',)


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display    = (
        'PlaceID', 'Name', 'ShortDescription',
        'opening_time', 'closing_time', 'duration',
        'AverageRating', 'TotalReviews',
    )
    search_fields   = ('Name', 'Description', 'ShortDescription')
    list_filter     = ('Location__Area__Governorate',)
    readonly_fields = ('AverageRating', 'TotalReviews')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display    = ('EventID', 'Name', 'EventType', 'StartDate', 'StartTime', 'AverageRating')
    search_fields   = ('Name', 'EventType')
    list_filter     = ('EventType', 'StartDate')
    readonly_fields = ('AverageRating', 'TotalReviews')


# ─────────────────────────────────────────────
# ROLE
# ─────────────────────────────────────────────

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display  = ('RoleID', 'RoleName')
    search_fields = ('RoleName',)


# ─────────────────────────────────────────────
# NATIONALITY
# ─────────────────────────────────────────────

@admin.register(Nationality)
class NationalityAdmin(admin.ModelAdmin):
    list_display  = ('NationalityID', 'Nationality_Name')
    search_fields = ('Nationality_Name',)


# ─────────────────────────────────────────────
# USER  — full changelist_view override
# USER is a reserved word in MySQL so we bypass
# the ORM completely for the list page.
# ─────────────────────────────────────────────

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    readonly_fields = ('Password',)

    def changelist_view(self, request, extra_context=None):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT u.UserID, u.Name, u.First_Name, u.Last_Name,
                       u.Email, u.BirthDate, n.Nationality_Name, u.RoleID
                FROM `USER` u
                LEFT JOIN `NATIONALITIES` n ON u.NationalityID = n.NationalityID
                ORDER BY u.UserID DESC
                """
            )
            rows = cursor.fetchall()

        add_url = "/admin/user_management/user/add/"
        headers = (
            "<th>UserID</th><th>Name</th><th>First Name</th><th>Last Name</th>"
            "<th>Email</th><th>BirthDate</th><th>Nationality</th><th>RoleID</th><th>Actions</th>"
        )

        rows_html = ""
        for row in rows:
            change_url = f"/admin/user_management/user/{row[0]}/change/"
            delete_url = f"/admin/user_management/user/{row[0]}/delete/"
            cells = "".join(f"<td>{v if v is not None else '—'}</td>" for v in row)
            cells += (
                f'<td>'
                f'<a href="{change_url}">Edit</a> | '
                f'<a href="{delete_url}" style="color:red">Delete</a>'
                f'</td>'
            )
            rows_html += f"<tr>{cells}</tr>"

        html = f"""<!DOCTYPE html>
<html>
<head>
  <title>Users | Kemet Admin</title>
  <link rel="stylesheet" type="text/css" href="/static/admin/css/base.css">
  <style>
    #content {{ padding: 20px; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 16px; }}
    th, td {{ border: 1px solid #ccc; padding: 8px 12px; text-align: left; }}
    th {{ background: #417690; color: white; }}
    tr:nth-child(even) {{ background: #f9f9f9; }}
    .addlink {{ margin-left: 10px; font-size: 14px; }}
  </style>
</head>
<body id="django-admin">
<div id="header"><div id="branding"><h1 id="site-name">Kemet Admin</h1></div></div>
<div id="content">
  <h1>Users &nbsp; <a class="addlink" href="{add_url}">+ Add User</a></h1>
  <p>{len(rows)} user(s) in database</p>
  <table>
    <thead><tr>{headers}</tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>
</body>
</html>"""
        return HttpResponse(html)

    def get_queryset(self, request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT UserID FROM `USER`")
            ids = [row[0] for row in cursor.fetchall()]
        return User.objects.filter(pk__in=ids) if ids else User.objects.none()


# ─────────────────────────────────────────────
# INTERACTIONS
# ─────────────────────────────────────────────

@admin.register(PlaceReview)
class PlaceReviewAdmin(admin.ModelAdmin):
    list_display = ('ReviewID', 'get_user', 'Place', 'rating')
    list_filter  = ('rating', 'Place')

    def get_user(self, obj):
        return obj.User_id
    get_user.short_description = 'id'

    def get_queryset(self, request):
        return PlaceReview.objects.only('ReviewID', 'User_id', 'Place_id', 'rating')


@admin.register(EventReview)
class EventReviewAdmin(admin.ModelAdmin):
    list_display = ('ReviewID', 'get_user', 'Event', 'rating')
    list_filter  = ('rating', 'Event')

    def get_user(self, obj):
        return obj.User_id
    get_user.short_description = 'id'

    def get_queryset(self, request):
        return EventReview.objects.only('ReviewID', 'User_id', 'Event_id', 'rating')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('FavoriteID', 'get_user', 'Place')
    list_filter  = ('Place',)

    def get_user(self, obj):
        return obj.User_id
    get_user.short_description = 'id'

    def get_queryset(self, request):
        return Favorite.objects.only('FavoriteID', 'User_id', 'Place_id')


@admin.register(WishList)
class WishListAdmin(admin.ModelAdmin):
    list_display = ('ListID', 'User', 'Place', 'Event')
    list_filter  = ('Place', 'Event')


# ─────────────────────────────────────────────
# USER CLICKS
# ─────────────────────────────────────────────

@admin.register(UserClicks)
class UserClicksAdmin(admin.ModelAdmin):
    list_display    = ('ClickID', 'get_user', 'Category', 'ClickTime')
    list_filter     = ('Category',)
    readonly_fields = ('ClickTime',)

    def get_user(self, obj):
        return obj.User_id
    get_user.short_description = 'id'

    def get_queryset(self, request):
        return UserClicks.objects.only('ClickID', 'User_id', 'Category_id', 'ClickTime')


# ─────────────────────────────────────────────
# TICKETING
# ─────────────────────────────────────────────

@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display  = ('TicketTypeID', 'Name')
    search_fields = ('Name',)


@admin.register(TicketCategory)
class TicketCategoryAdmin(admin.ModelAdmin):
    list_display  = ('TicketCategoryID', 'Name', 'TicketType')
    search_fields = ('Name',)
    list_filter   = ('TicketType',)


@admin.register(TicketPlace)
class TicketPlaceAdmin(admin.ModelAdmin):
    list_display  = ('TicketID', 'Place', 'TicketCategory', 'Price', 'Currency')
    list_filter   = ('Currency', 'TicketCategory')
    search_fields = ('Place__Name',)


@admin.register(TicketEvent)
class TicketEventAdmin(admin.ModelAdmin):
    list_display  = ('TicketID', 'Event', 'TicketCategory', 'Price', 'Currency')
    list_filter   = ('Currency', 'TicketCategory')
    search_fields = ('Event__Name',)


# ─────────────────────────────────────────────
# JUNCTION TABLES
# ─────────────────────────────────────────────

@admin.register(PlaceCategory)
class PlaceCategoryAdmin(admin.ModelAdmin):
    list_display  = ('PlaceCategoryID', 'Place', 'Category')
    list_filter   = ('Category',)
    search_fields = ('Place__Name',)


@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display  = ('Event_CategoryID', 'Event', 'Category')
    list_filter   = ('Category',)
    search_fields = ('Event__Name',)


@admin.register(UserInterest)
class UserInterestAdmin(admin.ModelAdmin):
    list_display = ('UserInterestID', 'get_user', 'Category')
    list_filter  = ('Category',)

    def get_user(self, obj):
        return obj.User_id
    get_user.short_description = 'id'

    def get_queryset(self, request):
        return UserInterest.objects.only('UserInterestID', 'User_id', 'Category_id')


# ─────────────────────────────────────────────
# PHOTO TABLES
# ─────────────────────────────────────────────

@admin.register(PhotoPlace)
class PhotoPlaceAdmin(admin.ModelAdmin):
    list_display  = ('ImageID', 'Place', 'ImageURL')
    search_fields = ('Place__Name',)
    list_filter   = ('Place',)


@admin.register(PhotoEvent)
class PhotoEventAdmin(admin.ModelAdmin):
    list_display  = ('ImageID', 'Event', 'ImageURL')
    search_fields = ('Event__Name',)
    list_filter   = ('Event',)


# ─────────────────────────────────────────────
# ADMIN ACTION LOG
# ─────────────────────────────────────────────

@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display    = ('action_time', 'user', 'content_type', 'object_repr', 'action_flag', 'change_message')
    list_filter     = ('action_flag', 'content_type')
    search_fields   = ('user__username', 'object_repr', 'change_message')
    readonly_fields = ('action_time', 'user', 'content_type', 'object_id', 'object_repr', 'action_flag', 'change_message')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
