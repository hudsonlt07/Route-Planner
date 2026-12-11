# Route Planner

A Python program that finds the fastest driving route between two places in Sioux City, Iowa and draws it on a map.

Documentation: https://hudsonlt07.github.io/Route-Planner/

## Problem

For this project I wanted to find the fastest way to drive between two places in Sioux City, similar to what Google Maps does. A road map can be treated as a graph where the intersections are nodes and the roads between them are edges. If each edge is weighted by how long it takes to drive that road, the fastest route is just the shortest path through the graph.

## What I did

I used OSMnx to download Sioux City's road network from OpenStreetMap. OSMnx turns it into a directed graph (so one-way streets only go one way) with about 3,700 intersections and 10,500 road segments.

Next I gave every road a travel time. OpenStreetMap has the posted speed limit for some roads, mostly the main ones, and those are used when they exist. For roads without one, I used typical speed limits for that kind of road, like 25 mph for residential streets. Travel time is the length of the road divided by its speed.

To find the route, the program looks up the coordinates of the two addresses, finds the nearest intersection to each, and runs Dijkstra's algorithm (NetworkX's `shortest_path`) using travel time as the weight.

Adding up the travel times assumes you never stop, which isn't realistic, so I added 10 seconds for every intersection along the route to account for stop signs and stoplights.

Sioux City has a lot of railroad crossings, and getting stuck behind a train can take a while. I downloaded the train tracks from OpenStreetMap and added 2 minutes to any road that crosses them at street level. Roads on bridges don't get the extra time, so the program prefers overpasses when they aren't too far out of the way.

Finally, Folium draws the route on an interactive map and saves it to `route_map.html`.

## Results

Example run from Bacon Creek Park to the Dorothy Pecaut Nature Center:

```
Enter starting address: 5015 Correctionville Rd, Sioux City, IA
Enter destination address: 4500 Sioux River Rd, Sioux City, IA
Distance: 9.8 miles
Estimated drive time: 24.4 minutes
```

![Route from Bacon Creek Park to the Dorothy Pecaut Nature Center](images/route_map.png)

Some things it doesn't do well:

- Only about 30% of the roads have a posted speed limit in OpenStreetMap, so most residential street speeds are estimates.
- It doesn't count time spent turning, so sometimes it picks a route with more turns than a person would.
- It doesn't know about traffic, and the train delay is an average. It can't tell if a train is actually coming.

## How to run

You need Python 3.12 and uv.

```
uv venv .venv --python 3.12
uv pip install osmnx networkx folium scikit-learn
uv run python src/routePlanner.py
```

Type the start and destination when it asks. Put the city at the end of the address (like `5015 Correctionville Rd, Sioux City, IA`) or it might find a street with the same name somewhere else. Then open `route_map.html` in a browser to see the route.

The first run takes a minute or so to download the map data. After that it's saved in the `cache` folder.

## AI help

I used Claude Opus to help with the train crossing part of the program. It helped me write the `avoid_train_crossings` function, which finds the roads that cross train tracks and adds extra time to them so the route avoids them, and figure out how to skip roads on bridges so overpasses still get used.

Claude also suggested using a dictionary of speed limits for each type of road, since many side streets in OpenStreetMap don't have a speed limit listed.

