from django.db import models

from django.core.cache import cache

class ContactForm(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('resolved', 'Resolved'),
    ]
    
    name = models.CharField(max_length=255, blank=False, null=False)
    subject = models.CharField(max_length=255, blank=False, null=False)
    message = models.TextField(blank=False, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')

    def __str__(self):
        return f"{self.name} - {self.subject}"
    
    class Meta:
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"
        db_table = "contact_form"
        ordering = ['-created_at']


class Gallery(models.Model):
    title = models.CharField(max_length=255, blank=False, null=False)
    image = models.TextField(blank=True)


    def __str__(self):
        return f"{self.title}"
    
    class Meta:
        verbose_name = "gallery"
        verbose_name_plural = "gallery"
        db_table = "gallery"
        ordering = ['-id']
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        cache.delete('gallery_page_cache_key')

    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        cache.delete('gallery_page_cache_key')
