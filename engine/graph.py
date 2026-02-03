from typing import Callable, Dict, Any, Optional

START = "__START__"
END = "__END__"


class CompiledGraph:
    def __init__(self, nodes, edges, conditional, entry_point):
        self.nodes = nodes
        self.edges = edges
        self.conditional = conditional
        self.entry_point = entry_point

    def invoke(self, state: Dict[str, Any]):
        # simple loop execution until END
        current = self.entry_point
        while True:
            if current == END:
                break
            node = self.nodes.get(current)
            if node is None:
                raise RuntimeError(f"No node named {current}")
            result = node(state)
            # determine next
            # if node returned a string override
            if isinstance(result, str):
                current = result
                continue
            # if decision present, check conditional routing
            decision = state.get("decision") or {}
            if isinstance(decision, dict):
                intent = decision.get("intent")
            else:
                intent = getattr(decision, "intent", None)
            if current in self.conditional:
                route_fn = self.conditional[current]
                next_node = route_fn(state)
            else:
                nexts = self.edges.get(current, [])
                next_node = nexts[0] if nexts else END
            current = next_node
        return state


class StateGraph:
    def __init__(self, state_type=None):
        self.nodes: Dict[str, Callable] = {}
        self.edges: Dict[str, list] = {}
        self.conditional: Dict[str, Callable] = {}
        self.entry_point: Optional[str] = None

    def add_node(self, name: str, fn: Callable):
        self.nodes[name] = fn

    def add_edge(self, a: str, b: str):
        self.edges.setdefault(a, []).append(b)

    def add_conditional_edges(self, node_name: str, route_fn: Callable, mapping: Dict[str, str]):
        self.conditional[node_name] = route_fn

    def set_entry_point(self, name: str):
        self.entry_point = name

    def compile(self) -> CompiledGraph:
        return CompiledGraph(self.nodes, self.edges, self.conditional, self.entry_point)
