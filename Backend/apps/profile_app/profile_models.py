from django.db import models
from django.utils import timezone
from ..user_management.models import User, Place, Event


# ─────────────────────────────────────────────
# PROFILE PICTURE
# ─────────────────────────────────────────────

class ProfilePicture(models.Model):
    User     = models.OneToOneField(User, on_delete=models.CASCADE,
                                    db_column='UserID', related_name='profile_picture')
    ImageURL = models.ImageField(upload_to='profile_pictures/', db_column='ImageURL')

    class Meta:
        db_table = 'PROFILE_PICTURE'

    def __str__(self):
        return f"ProfilePicture — User {self.User_id}"


# ─────────────────────────────────────────────
# VIEWED HISTORY
# ─────────────────────────────────────────────

class ViewedHistory(models.Model):
    User     = models.ForeignKey(User,  on_delete=models.CASCADE,
                                 db_column='UserID',  related_name='viewed_history')
    Place    = models.ForeignKey(Place, on_delete=models.CASCADE,
                                 db_column='PlaceID', related_name='viewed_by')
    ViewedAt = models.DateTimeField(db_column='ViewedAt', default=timezone.now)

    class Meta:
        db_table        = 'VIEWED_HISTORY'
        ordering        = ['-ViewedAt']
        unique_together = ('User', 'Place')

    def __str__(self):
        return f"User {self.User_id} viewed Place {self.Place_id}"
