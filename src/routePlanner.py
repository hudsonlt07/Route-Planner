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

ox.settings.log_console = False # Useful for debugging

PLACE = 'Sioux City, Iowa, USA'

# Typical US city speed limits (km/h) for roads with no posted "maxspeed" tag.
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
INTERSECTION_DELAY = 10
TRAIN_DELAY = 120

def avoid_train_crossings(G, trains):
    """
    Add time to roads that cross train tracks so routes avoid them.
    
    Parameters
    ----------
    G (networkx.DiGraph):
        The graph representing the street network.
    trains (geopandas.GeoDataFrame):
        A GeoDataFrame containing the train tracks.

    Attributes
    ----------
    TRAIN_DELAY (int):
        The time (in seconds) to add to roads that cross train tracks.

    Returns
    -------
    networkx.DiGraph:
        The updated graph with added travel times.
    """
    tracks = trains.union_all()
    roads = ox.graph_to_gdfs(G, nodes=False)
    if 'bridge' in roads:
        roads = roads[roads['bridge'].isna()]   # bridges go over the tracks, no wait
    for u, v, k in roads[roads.intersects(tracks)].index:
        G.edges[u, v, k]['travel_time'] += TRAIN_DELAY
    return G

def plan_route(start_address, end_address, output_file="route_map.html"):
    """
    Plans a route between two addresses and saves the route map to an HTML file.

    Parameters
    ----------
    start_address (str):
        The starting address.
    end_address (str): 
        The destination address.
    output_file (str): 
        The name of the output HTML file to save the route map.

    Attributes
    ----------
    PLACE (str):
        The location for which to download street network data.
    DEFAULT_SPEEDS (dict):
        Typical city speed limits (km/h) for roads with no posted "maxspeed" tag.
    INTERSECTION_DELAY (int):
        Rough average time (seconds) lost at each intersection for stop signs and lights.

    Returns
    -------
    None
    """
    # Download street network data for a specific location
    G = ox.graph_from_place(PLACE, network_type='drive')
    G = ox.routing.add_edge_speeds(G, hwy_speeds=DEFAULT_SPEEDS)
    G = ox.routing.add_edge_travel_times(G)
    trains = ox.features_from_place(PLACE, tags={'railway': 'rail'})
    G = avoid_train_crossings(G, trains)
    start_lat, start_lon = ox.geocode(start_address)
    end_lat, end_lon = ox.geocode(end_address)

    origin = ox.distance.nearest_nodes(G, X=start_lon, Y=start_lat)
    destination = ox.distance.nearest_nodes(G, X=end_lon, Y=end_lat)
    route = nx.shortest_path(G, origin, destination, weight='travel_time')

    travel_time = 0
    distance = 0
    for u, v in zip(route[:-1], route[1:]):
        edge = min(G[u][v].values(), key=lambda e: e['travel_time'])
        travel_time += edge['travel_time']
        distance += edge['length']
    travel_time += INTERSECTION_DELAY * (len(route) - 2)
    print(f"Distance: {distance / 1609.34:.1f} miles")
    print(f"Estimated drive time: {travel_time / 60:.1f} minutes")
    route_coords = [(G.nodes[node]["y"], G.nodes[node]["x"]) for node in route]
    route_map = folium.Map(location=route_coords[0], zoom_start=13)
    folium.PolyLine(route_coords, color="blue", weight=5, opacity=0.8).add_to(route_map)
    folium.Marker(route_coords[0], popup="Origin", icon=folium.Icon(color="green")).add_to(route_map)
    folium.Marker(route_coords[-1], popup="Destination", icon=folium.Icon(color="red")).add_to(route_map)

    route_map.save(output_file)


if __name__ == '__main__':
    """Runs if file called as script as opposed to being imported as a library
    """
    start_address = input("Enter starting address: ")
    end_address = input("Enter destination address: ")
    plan_route(start_address, end_address)
