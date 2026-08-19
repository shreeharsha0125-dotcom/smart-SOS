import heapq
from typing import Dict, List, Tuple, Optional

class RoadNetworkGraph:
    """Road network graph with Dijkstra's shortest path routing."""
    def __init__(self):
        self.adj_list: Dict[str, List[Tuple[str, float]]] = {}

    def add_edge(self, u: str, v: str, travel_time_minutes: float):
        self.adj_list.setdefault(u, []).append((v, travel_time_minutes))
        self.adj_list.setdefault(v, []).append((u, travel_time_minutes))

    def shortest_path(self, start_node: str, target_node: str) -> Tuple[float, List[str]]:
        distances: Dict[str, float] = {node: float('inf') for node in self.adj_list}
        previous_nodes: Dict[str, Optional[str]] = {node: None for node in self.adj_list}

        distances[start_node] = 0.0
        pq: List[Tuple[float, str]] = [(0.0, start_node)]

        while pq:
            current_dist, current_node = heapq.heappop(pq)

            if current_node == target_node:
                break

            if current_dist > distances[current_node]:
                continue

            for neighbor, weight in self.adj_list.get(current_node, []):
                distance = current_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous_nodes[neighbor] = current_node
                    heapq.heappush(pq, (distance, neighbor))

        path: List[str] = []
        curr = target_node
        while curr is not None:
            path.append(curr)
            curr = previous_nodes.get(curr)
        path.reverse()

        return distances.get(target_node, float('inf')), path