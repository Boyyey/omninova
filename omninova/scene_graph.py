from typing import Dict, List, Tuple
import networkx as nx


def build_scene_graph(objects: List[str], bboxes: List[Tuple[int, int, int, int]]) -> nx.DiGraph:
	G = nx.DiGraph()
	for oid, bbox in zip(objects, bboxes):
		G.add_node(oid, bbox=bbox)
	# Simple left/right relations
	for i, (oi, bi) in enumerate(zip(objects, bboxes)):
		xi, yi, wi, hi = bi
		ci = xi + wi / 2
		for j, (oj, bj) in enumerate(zip(objects, bboxes)):
			if i == j:
				continue
			xj, yj, wj, hj = bj
			cj = xj + wj / 2
			if ci < cj:
				G.add_edge(oi, oj, predicate="left_of")
			else:
				G.add_edge(oi, oj, predicate="right_of")
	return G


def graph_to_text(G: nx.DiGraph) -> str:
	lines: List[str] = []
	for n, data in G.nodes(data=True):
		lines.append(f"Object [{n}] bbox={data.get('bbox')}")
	for u, v, data in G.edges(data=True):
		lines.append(f"[{u}] - {data.get('predicate')} -> [{v}]")
	return "\n".join(lines)
