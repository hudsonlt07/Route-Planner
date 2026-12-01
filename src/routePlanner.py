"""
routePlanner.py
====================================
Program that shows the best route between two points in a map.

| Author: Logan Hudson
| Date: 2026 November 24
"""

import osmnx as ox
import networkx as nx
import folium

# Download street network data for a specific location
G = ox.graph_from_place('Sioux City, Iowa, USA', network_type='drive')

# Add speed limits (km/h) to each road from OSM "maxspeed" tags.
# Roads without a posted limit get the average speed for their road type.
G = ox.routing.add_edge_speeds(G)
G = ox.routing.add_edge_travel_times(G)

# Download train tracks in the same area
trains = ox.features_from_place('Sioux City, Iowa, USA', tags={'railway': 'rail'})

# Find fastest path between two points (by travel time instead of distance)
origin = ox.distance.nearest_nodes(G, X=-96.3596, Y=42.4756)  # Example coordinates for origin
destination = ox.distance.nearest_nodes(G, X=-96.4155, Y=42.5258)  # Example coordinates for destination
route = nx.shortest_path(G, origin, destination, weight='travel_time')

# Print an estimated drive time for the route
travel_time = sum(G[u][v][0]['travel_time'] for u, v in zip(route[:-1], route[1:]))
print(f"Estimated drive time: {travel_time / 60:.1f} minutes")

# Visualize the route on a map
route_coords = [(G.nodes[node]["y"], G.nodes[node]["x"]) for node in route]

# Center the map on the starting point (use index)
route_map = folium.Map(location=route_coords[0], zoom_start=13)

# Draw the route line (this takes the full list)
folium.PolyLine(route_coords, color="blue", weight=5, opacity=0.8).add_to(route_map)

# Draw the train tracks as dashed black lines
folium.GeoJson(
    trains[trains.geometry.type == 'LineString'],
    name="Train Routes",
    style_function=lambda f: {"color": "black", "weight": 2, "dashArray": "5, 5"},
).add_to(route_map)

# Add start ([0]) and end ([-1]) markers
folium.Marker(route_coords[0], popup="Origin", icon=folium.Icon(color="green")).add_to(route_map)
folium.Marker(route_coords[-1], popup="Destination", icon=folium.Icon(color="red")).add_to(route_map)

route_map.save("route_map.html")



if __name__ == '__main__':
    """Runs if file called as script as opposed to being imported as a library
    """
