"""Career transition map: stepping-stone careers between today's best match and a goal career.

Graph: every occupation is a node. Two occupations are linked when they share technology:
similarity = IDF-weighted overlap of their O*NET tools (weighted Jaccard), and each node keeps
its NEIGHBOURS most similar occupations. The route from the best match to the goal is the
shortest path with edge cost (1 - similarity), so it prefers small, realistic moves. Each node
on the route shows the candidate's own model score and rank, and each move shows the tools the
two careers share. Built once per model load.
"""
import heapq

import numpy as np
from scipy import sparse

from . import insights
from .job_matching_training_output import inference

NEIGHBOURS = 8
SHARED_SHOWN = 6
_graph = None
_graph_model = None


def _build():
    keys = list(inference.IDF)
    col = {k: i for i, k in enumerate(keys)}
    rows, cols, vals = [], [], []
    for j, job in enumerate(inference.jobs):
        for k in job["tech"]:
            if k in col:
                rows.append(j)
                cols.append(col[k])
                vals.append(inference.IDF[k])
    m = sparse.csr_matrix((vals, (rows, cols)), shape=(len(inference.jobs), len(keys)))
    binary = (m > 0).astype(float)
    weight = np.asarray(m.sum(axis=1)).ravel()
    # Weighted Jaccard for 0/IDF vectors: shared IDF mass / union IDF mass.
    idf = np.asarray([inference.IDF[k] for k in keys])
    shared = (binary.multiply(idf)) @ binary.T
    shared = shared.toarray()
    union = weight[:, None] + weight[None, :] - shared
    sim = np.where(union > 0, shared / np.maximum(union, 1e-12), 0.0)
    np.fill_diagonal(sim, 0.0)
    neighbours = {}
    for j in range(len(sim)):
        best = np.argsort(-sim[j])[:NEIGHBOURS]
        neighbours[j] = [(int(n), float(sim[j, n])) for n in best if sim[j, n] > 0]
    # Make links symmetric so a route can go both ways.
    for j, links in list(neighbours.items()):
        for n, s in links:
            if all(x != j for x, _ in neighbours[n]):
                neighbours[n].append((j, s))
    return {"neighbours": neighbours}


def graph():
    global _graph, _graph_model
    if _graph is None or _graph_model is not inference.model:
        _graph = _build()
        _graph_model = inference.model
    return _graph


def _route(start, goal):
    links = graph()["neighbours"]
    dist, prev, heap = {start: 0.0}, {}, [(0.0, start)]
    while heap:
        d, node = heapq.heappop(heap)
        if node == goal:
            break
        if d > dist.get(node, float("inf")):
            continue
        for n, s in links[node]:
            nd = d + (1.0 - s)
            if nd < dist.get(n, float("inf")):
                dist[n], prev[n] = nd, node
                heapq.heappush(heap, (nd, n))
    if goal not in dist:
        return None
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    return path[::-1]


def _shared(a, b, have):
    ja, jb = inference.jobs[a]["tech"], inference.jobs[b]["tech"]
    common = [k for k in ja if k in jb and k in inference.IDF]
    common.sort(key=lambda k: (k not in have, -inference.IDF[k]))
    return [{"tool": jb[k]["label"], "have": k in have} for k in common[:SHARED_SHOWN]], len(common)


def compute_transition(soft_input, tech_input, result, target_code):
    if "_state" in result:                       # experience mode: evidence scores, no CV tools
        scores, ranks, have = result["_state"]["scores"], result["_state"]["ranks"], set()
    else:
        session = insights._Session(soft_input, tech_input)
        _, raw, scores = session.score(session.levels)
        ranks = session.ranks(raw, scores)
        have = {k for k, v in session.levels.items() if v > 0}
    start = insights._job_index(result["best_job"]["onet_soc_code"])
    goal = insights._job_index(target_code)
    path = [start] if start == goal else _route(start, goal)
    links = graph()["neighbours"]

    def node(i):
        return {"job": inference.jobs[i]["title"], "code": inference.jobs[i]["code"],
                "score": round(float(scores[i]), 2), "rank": int(ranks[i])}

    steps, nearby = [], []
    if path:
        for a, b in zip(path, path[1:]):
            shared, count = _shared(a, b, have)
            similarity = next((s for n, s in links[a] if n == b), 0.0)
            steps.append({"from": inference.jobs[a]["title"], "to": inference.jobs[b]["title"],
                          "similarity": round(similarity, 3), "shared_tools": shared, "shared_count": count})
        on_path = set(path)
        for i in path:
            for n, s in sorted(links[i], key=lambda x: -x[1])[:3]:
                if n not in on_path and all(x["code"] != inference.jobs[n]["code"] for x in nearby):
                    nearby.append({**node(n), "near": inference.jobs[i]["title"], "similarity": round(s, 3)})
    return {
        "start": node(start), "goal": node(goal),
        "path": [node(i) for i in path] if path else [],
        "steps": steps, "nearby": nearby[:9], "reachable": bool(path),
        "meaning": ("Careers are linked when they share O*NET tools (IDF-weighted overlap); the route takes the "
                    "smallest moves. Scores and ranks on each career are your own model results. Stepping stones are "
                    "suggestions based on shared skills, not observed career histories."),
    }
