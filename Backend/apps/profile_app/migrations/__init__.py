
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        
        ('user_management', '__init__'),
    ]

    operations = [
        migrations.CreateModel(
            name='ProfilePicture',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('ImageURL', models.TextField(db_column='ImageURL')),
                ('User', models.OneToOneField(
                    db_column='UserID',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='profile_picture',
                    to='user_management.user',
                )),
            ],
            options={
                'db_table': 'PROFILE_PICTURE',
            },
        ),
        migrations.CreateModel(
            name='ViewedHistory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('ViewedAt', models.DateTimeField(db_column='ViewedAt', default=django.utils.timezone.now)),
                ('Place', models.ForeignKey(
                    db_column='PlaceID',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='viewed_by',
                    to='user_management.place',
                )),
                ('User', models.ForeignKey(
                    db_column='UserID',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='viewed_history',
                    to='user_management.user',
                )),
            ],
            options={
                'db_table': 'VIEWED_HISTORY',
                'ordering': ['-ViewedAt'],
            },
        ),
        migrations.AlterUniqueTogether(
            name='viewedhistory',
            unique_together={('User', 'Place')},
        ),
    ]
