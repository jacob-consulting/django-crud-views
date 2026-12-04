from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("workflow", "0002_translatable_verbose_names"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="campaign",
            options={"ordering": ["name"], "verbose_name": "campaign", "verbose_name_plural": "campaigns"},
        ),
    ]
