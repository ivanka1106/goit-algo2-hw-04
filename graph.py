from collections import deque, defaultdict

def edmonds_karp(capacity, source, sink):
    """
    Edmonds–Karp algorithm (BFS-based Ford–Fulkerson) for max flow.
    Returns: (max_flow_value, flow_dict)
    """
    # Residual graph
    res = defaultdict(lambda: defaultdict(float))
    for u in capacity:
        for v, c in capacity[u].items():
            res[u][v] += c
            res[v][u] += 0.0  # reverse edge

    flow = defaultdict(lambda: defaultdict(float))
    maxflow = 0.0

    def bfs_find_augmenting_path():
        parent = {source: None}
        q = deque([source])

        while q:
            u = q.popleft()
            for v, c in res[u].items():
                if c > 1e-9 and v not in parent:
                    parent[v] = u
                    if v == sink:
                        # Reconstruct path and find bottleneck
                        path_edges = []
                        bottleneck = float("inf")
                        cur = sink
                        while parent[cur] is not None:
                            p = parent[cur]
                            bottleneck = min(bottleneck, res[p][cur])
                            path_edges.append((p, cur))
                            cur = p
                        path_edges.reverse()
                        return path_edges, bottleneck
                    q.append(v)

        return None, 0.0

    while True:
        path, bott = bfs_find_augmenting_path()
        if bott == 0:
            break

        maxflow += bott
        for u, v in path:
            res[u][v] -= bott
            res[v][u] += bott
            flow[u][v] += bott
            flow[v][u] -= bott

    return maxflow, flow


def decompose_paths(flow, source, sink):
    """
    Decomposes a feasible flow into source->sink paths with weights.
    Returns list of (path_nodes, path_flow).
    """
    remaining = defaultdict(lambda: defaultdict(float))
    for u in flow:
        for v, f in flow[u].items():
            if f > 1e-9:
                remaining[u][v] = f

    def find_path_dfs():
        stack = [(source, [source])]
        while stack:
            u, path = stack.pop()
            if u == sink:
                return path
            for v in list(remaining[u].keys()):
                if remaining[u][v] > 1e-9:
                    stack.append((v, path + [v]))
        return None

    paths = []
    while True:
        p = find_path_dfs()
        if not p:
            break

        bott = float("inf")
        for i in range(len(p) - 1):
            bott = min(bott, remaining[p[i]][p[i + 1]])

        for i in range(len(p) - 1):
            u, v = p[i], p[i + 1]
            remaining[u][v] -= bott
            if remaining[u][v] <= 1e-9:
                del remaining[u][v]

        paths.append((p, bott))

    return paths


def build_capacity():
    """
    Builds the logistics network as a flow graph with a super-source SS and super-sink TT.
    """
    SS, TT = "SS", "TT"
    capacity = defaultdict(dict)

    # Terminal -> Warehouse
    capacity["T1"]["W1"] = 25
    capacity["T1"]["W2"] = 20
    capacity["T1"]["W3"] = 15
    capacity["T2"]["W3"] = 15
    capacity["T2"]["W4"] = 30
    capacity["T2"]["W2"] = 10

    # Warehouse -> Shop
    capacity["W1"]["S1"] = 15
    capacity["W1"]["S2"] = 10
    capacity["W1"]["S3"] = 20

    capacity["W2"]["S4"] = 15
    capacity["W2"]["S5"] = 10
    capacity["W2"]["S6"] = 25

    capacity["W3"]["S7"] = 20
    capacity["W3"]["S8"] = 15
    capacity["W3"]["S9"] = 10

    capacity["W4"]["S10"] = 20
    capacity["W4"]["S11"] = 10
    capacity["W4"]["S12"] = 15
    capacity["W4"]["S13"] = 5
    capacity["W4"]["S14"] = 10

    # Super source -> terminals (upper bounds of terminal output)
    capacity[SS]["T1"] = 60  # 25+20+15
    capacity[SS]["T2"] = 55  # 15+30+10

    # Shops -> super sink
    # In this network each shop has exactly one incoming warehouse edge, so its max outgoing to TT
    # can be set to that incoming capacity.
    for i in range(1, 15):
        shop = f"S{i}"
        incoming = None
        for w in ["W1", "W2", "W3", "W4"]:
            if shop in capacity[w]:
                incoming = capacity[w][shop]
                break
        if incoming is not None:
            capacity[shop][TT] = incoming

    return capacity, SS, TT


def main():
    capacity, SS, TT = build_capacity()

    maxflow, flow = edmonds_karp(capacity, SS, TT)
    paths = decompose_paths(flow, SS, TT)

    # Aggregate Terminal -> Shop using the decomposed SS->...->TT paths
    # Path structure: SS -> T? -> W? -> S? -> TT
    agg = defaultdict(float)
    for p, b in paths:
        terminal = p[1]   # "T1" or "T2"
        shop = p[-2]      # "S1"..."S14"
        agg[(terminal, shop)] += b

    # Print headline results
    print("MAX FLOW =", maxflow)
    for t in ["T1", "T2"]:
        total = sum(agg[(t, f"S{i}")] for i in range(1, 15))
        print(t, "total =", total)

    # Print the table Terminal -> Shop
    for t in ["T1", "T2"]:
        for i in range(1, 15):
            s = f"S{i}"
            val = agg[(t, s)]
            # If you want cleaner output, keep 2 decimals:
            print(t, s, round(val, 2))


if __name__ == "__main__":
    main()
