from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('profile_app', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='profilepicture',
            name='ImageURL',
            field=models.ImageField(upload_to='profile_pictures/', db_column='ImageURL'),
        ),
    ]
