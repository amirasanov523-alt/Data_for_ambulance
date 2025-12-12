from django.db import models
from django.contrib.postgres.fields import ArrayField

class RoadNode(models.Model):
    id = models.IntegerField(primary_key=True)
    lat = models.FloatField()
    lon = models.FloatField()

    def __str__(self):
        return f"Node {self.id} ({self.lat}, {self.lon})"

class RoadEdge(models.Model):
    ROAD_TYPES = (
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('residential', 'Residential'),
    )

    id = models.IntegerField(primary_key=True)
    start_node = models.ForeignKey(RoadNode, on_delete=models.CASCADE, related_name='starting_edges')
    end_node = models.ForeignKey(RoadNode, on_delete=models.CASCADE, related_name='ending_edges')
    length_m = models.FloatField()
    speed_kmh = models.IntegerField(default=50)
    road_type = models.CharField(max_length=20, choices=ROAD_TYPES)
    
    # Store geometry as a list of [lat, lon] points. 
    # In a real GIS app, use GeoDjango's LineStringField.
    geometry = models.JSONField() 

    def __str__(self):
        return f"Edge {self.id} ({self.road_type})"

class KeyPoint(models.Model):
    TYPES = (
        ('hospital', 'Hospital'),
        ('ambulance_station', 'Ambulance Station'),
        ('call_point', 'Call Point'),
    )

    name = models.CharField(max_length=100)
    lat = models.FloatField()
    lon = models.FloatField()
    type = models.CharField(max_length=50, choices=TYPES)

    def __str__(self):
        return f"{self.name} ({self.type})"

class TrafficEvent(models.Model):
    SEVERITY_CHOICES = (
        ('medium', 'Medium'),
        ('high', 'High'),
    )

    edge = models.ForeignKey(RoadEdge, on_delete=models.CASCADE, related_name='traffic_events')
    traffic_speed_kmh = models.IntegerField()
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)

    def __str__(self):
        return f"Traffic on Edge {self.edge_id}: {self.severity}"
