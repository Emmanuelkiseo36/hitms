from django.db import models


class FeatureFlag(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_enabled = models.BooleanField(default=True)
    is_core = models.BooleanField(default=False)
    depends_on = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='dependents')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class ThemeConfig(models.Model):
    hospital_name = models.CharField(max_length=200, default='Hospital')
    system_name = models.CharField(max_length=100, default='HITMS')
    logo_url = models.URLField(blank=True)
    favicon_url = models.URLField(blank=True)
    primary_color = models.CharField(max_length=7, default='#1e40af')
    secondary_color = models.CharField(max_length=7, default='#0891b2')
    dark_mode_default = models.BooleanField(default=False)
    sidebar_style = models.CharField(max_length=20, default='default')
    dashboard_title = models.CharField(max_length=200, default='Hospital IT Infrastructure')
    footer_text = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Theme Configuration'


class CustomFieldDefinition(models.Model):
    class FieldType(models.TextChoices):
        TEXT = 'TEXT', 'Text'
        NUMBER = 'NUMBER', 'Number'
        DATE = 'DATE', 'Date'
        DROPDOWN = 'DROPDOWN', 'Dropdown'
        CHECKBOX = 'CHECKBOX', 'Checkbox'
        RADIO = 'RADIO', 'Radio'
        EMAIL = 'EMAIL', 'Email'
        URL = 'URL', 'URL'
        TEXTAREA = 'TEXTAREA', 'Text Area'

    entity_type = models.CharField(max_length=50, default='device')
    field_key = models.CharField(max_length=100)
    label = models.CharField(max_length=200)
    field_type = models.CharField(max_length=20, choices=FieldType.choices, default=FieldType.TEXT)
    options = models.JSONField(default=list, blank=True)
    is_required = models.BooleanField(default=False)
    is_visible = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['entity_type', 'field_key']
        ordering = ['display_order', 'label']


class CustomFieldValue(models.Model):
    field_definition = models.ForeignKey(
        CustomFieldDefinition, on_delete=models.CASCADE, related_name='values'
    )
    device = models.ForeignKey(
        'devices.Device', on_delete=models.CASCADE, related_name='custom_field_values'
    )
    value = models.TextField(blank=True)

    class Meta:
        unique_together = ['field_definition', 'device']


class ConfigVersion(models.Model):
    config_type = models.CharField(max_length=50)
    version_number = models.PositiveIntegerField()
    configuration = models.JSONField()
    status = models.CharField(max_length=20, default='draft')  # draft, published, archived
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='config_versions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['config_type', 'version_number']
        ordering = ['-version_number']


class WidgetDefinition(models.Model):
    class Category(models.TextChoices):
        STATS = 'stats', 'Statistics'
        LIST = 'list', 'List'
        CHART = 'chart', 'Chart'
        STATUS = 'status', 'Status'

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.STATS)
    default_config = models.JSONField(default=dict, blank=True)
    min_columns = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return self.name


class PageLayout(models.Model):
    page_key = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=200)
    widgets = models.JSONField(default=list, help_text='Ordered widget placements')
    is_published = models.BooleanField(default=True)
    updated_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_layouts'
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['page_key']

    def __str__(self):
        return f'{self.title} ({self.page_key})'


DEFAULT_DASHBOARD_WIDGETS = [
    {'code': 'stat_total_devices', 'visible': True, 'order': 0, 'column': 0},
    {'code': 'stat_online', 'visible': True, 'order': 1, 'column': 0},
    {'code': 'stat_offline', 'visible': True, 'order': 2, 'column': 0},
    {'code': 'stat_warning', 'visible': True, 'order': 3, 'column': 0},
    {'code': 'stat_alerts', 'visible': True, 'order': 4, 'column': 0},
    {'code': 'recent_devices', 'visible': True, 'order': 5, 'column': 1},
    {'code': 'system_status', 'visible': True, 'order': 6, 'column': 1},
]
