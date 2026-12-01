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

ox.settings.log_console = True

PLACE = 'Sioux City, Iowa, USA'

# Skip osmnx's Overpass "status" check. When the status page returns nothing,
# osmnx pauses 60 seconds and retries, which makes the program look frozen.
ox.settings.overpass_rate_limit = False

# Typical US city speed limits (km/h) for roads with no posted "maxspeed" tag.
# Without these, osmnx guesses from other roads of the same type, which can be too fast.
DEFAULT_SPEEDS = {
    'residential': 40,    # 25 mph
    'unclassified': 40,   # 25 mph
    'tertiary': 48,       # 30 mph
    'secondary': 56,      # 35 mph
    'primary': 72,        # 45 mph
    'trunk': 89,          # 55 mph
    'motorway': 105,      # 65 mph
}

# Rough average time (seconds) lost at each intersection for stop signs and lights
INTERSECTION_DELAY = 8


def plan_route(start_address, end_address, output_file="route_map.html"):
    """Find the fastest driving route between two street addresses and save it as a map.

    :param start_address: Street address to start from
    :param end_address: Street address to go to
    :param output_file: HTML file to save the map to
    """
    # Download street network data for a specific location
    G = ox.graph_from_place(PLACE, network_type='drive')

    # Add speed limits (km/h) to each road from OSM "maxspeed" tags.
    # Roads without a posted limit get the average speed for their road type.
    G = ox.routing.add_edge_speeds(G, hwy_speeds=DEFAULT_SPEEDS)
    G = ox.routing.add_edge_travel_times(G)

    # Download train tracks in the same area
    trains = ox.features_from_place(PLACE, tags={'railway': 'rail'})

    # Convert the street addresses to (lat, lon) coordinates
    start_lat, start_lon = ox.geocode(start_address)
    end_lat, end_lon = ox.geocode(end_address)

    # Find fastest path between two points (by travel time instead of distance)
    origin = ox.distance.nearest_nodes(G, X=start_lon, Y=start_lat)
    destination = ox.distance.nearest_nodes(G, X=end_lon, Y=end_lat)
    route = nx.shortest_path(G, origin, destination, weight='travel_time')

    # Add up time and distance along the route. If two roads connect the same
    # intersections, use the faster one (the one shortest_path actually picked).
    travel_time = 0
    distance = 0
    for u, v in zip(route[:-1], route[1:]):
        edge = min(G[u][v].values(), key=lambda e: e['travel_time'])
        travel_time += edge['travel_time']
        distance += edge['length']

    # Account for slowing down at intersections along the way
    travel_time += INTERSECTION_DELAY * (len(route) - 2)

    print(f"Distance: {distance / 1609.34:.1f} miles")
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

    route_map.save(output_file)


if __name__ == '__main__':
    """Runs if file called as script as opposed to being imported as a library
    """
    start_address = input("Enter starting address: ")
    end_address = input("Enter destination address: ")
    plan_route(start_address, end_address)
