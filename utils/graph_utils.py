import os
import io
import itertools
from typing import Any, Dict, Iterable, List, Set, Tuple

import pandas as pd
import networkx as nx

try:
    import community as community_louvain  # python-louvain
except Exception:
    community_louvain = None

try:
    from qiskit_optimization import QuadraticProgram  # type: ignore
    from qiskit_optimization.algorithms import MinimumEigenOptimizer  # type: ignore
    from qiskit.algorithms import QAOA  # type: ignore
    from qiskit.primitives import Sampler  # type: ignore
    QISKIT_AVAILABLE = True
except Exception:
    QISKIT_AVAILABLE = False

try:
    from pyvis.network import Network
    PYVIS_AVAILABLE = True
except Exception:
    PYVIS_AVAILABLE = False

# Import quantum visualization
from .quantum_viz import QuantumOptimizationVisualizer, create_quantum_animation


REQUIRED_TXN_COLUMNS = {"from_account", "to_account", "amount", "timestamp"}


def parse_transactions_csv(buffer: io.BytesIO) -> pd.DataFrame:
    df = pd.read_csv(buffer)
    missing = REQUIRED_TXN_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(list(missing))}")
    # Basic normalization
    df["from_account"] = df["from_account"].astype(str)
    df["to_account"] = df["to_account"].astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    return df


def build_transaction_graph(df: pd.DataFrame) -> nx.Graph:
    G = nx.Graph()
    for _, row in df.iterrows():
        src = row["from_account"]
        dst = row["to_account"]
        amt = float(row["amount"]) if not pd.isna(row["amount"]) else 0.0
        if src == dst:
            continue
        if not G.has_edge(src, dst):
            G.add_edge(src, dst, weight=0.0, count=0)
        G[src][dst]["weight"] += amt
        G[src][dst]["count"] += 1
    return G


def detect_communities_with_fallback(G: nx.Graph) -> List[Set[str]]:
    if G.number_of_nodes() == 0:
        return []
    # Prefer Louvain if available
    if community_louvain is not None and G.number_of_nodes() > 1:
        partition = community_louvain.best_partition(G)
        communities: Dict[int, Set[str]] = {}
        for node, cid in partition.items():
            communities.setdefault(cid, set()).add(node)
        return list(communities.values())
    # Fallback to Girvan-Newman (first level)
    if G.number_of_edges() > 0:
        comp = nx.community.girvan_newman(G)
        first_level = tuple(sorted(c) for c in next(comp))
        return [set(c) for c in first_level]
    return [set(G.nodes())]


def _select_top_degree_nodes(G: nx.Graph, k: int = 10) -> Set[str]:
    degrees = sorted(G.degree, key=lambda x: x[1], reverse=True)
    return {node for node, _ in degrees[:k]}


def detect_fraud_nodes_quantum_fallback(G: nx.Graph, communities: List[Set[str]], run_id: str = None) -> Tuple[Set[str], str, Dict[str, Any]]:
    # Enhanced fraud detection with detailed analysis
    fraud_analysis = {
        "high_degree_nodes": set(),
        "high_value_nodes": set(),
        "suspicious_patterns": set(),
        "community_anomalies": set(),
        "risk_scores": {},
        "fraud_details": {}
    }
    
    # 1. High degree nodes (potential money mules)
    degrees = dict(G.degree())
    avg_degree = sum(degrees.values()) / len(degrees) if degrees else 0
    high_degree_threshold = avg_degree * 2
    
    for node, degree in degrees.items():
        if degree > high_degree_threshold:
            fraud_analysis["high_degree_nodes"].add(node)
            fraud_analysis["risk_scores"][node] = fraud_analysis["risk_scores"].get(node, 0) + 30
            fraud_analysis["fraud_details"][node] = {
                "risk_factors": ["High degree"],
                "degree": degree,
                "avg_degree": avg_degree,
                "total_transactions": 0,
                "total_amount": 0.0,
                "connected_accounts": list(G.neighbors(node))
            }
    
    # 2. High value nodes (large transaction amounts)
    node_values = {}
    for node in G.nodes():
        total_in = sum(data.get("weight", 0) for _, _, data in G.edges(node, data=True))
        total_out = sum(data.get("weight", 0) for _, _, data in G.in_edges(node, data=True)) if G.is_directed() else total_in
        node_values[node] = total_in + total_out
    
    avg_value = sum(node_values.values()) / len(node_values) if node_values else 0
    high_value_threshold = avg_value * 3
    
    for node, value in node_values.items():
        if value > high_value_threshold:
            fraud_analysis["high_value_nodes"].add(node)
            fraud_analysis["risk_scores"][node] = fraud_analysis["risk_scores"].get(node, 0) + 40
            if node not in fraud_analysis["fraud_details"]:
                fraud_analysis["fraud_details"][node] = {
                    "risk_factors": [],
                    "total_transactions": 0,
                    "total_amount": value,
                    "connected_accounts": list(G.neighbors(node))
                }
            fraud_analysis["fraud_details"][node]["risk_factors"].append("High value")
            fraud_analysis["fraud_details"][node]["total_amount"] = value
    
    # 3. Suspicious patterns (rapid transactions, circular patterns)
    for node in G.nodes():
        neighbors = list(G.neighbors(node))
        if len(neighbors) >= 3:
            # Check for circular patterns
            for n1, n2 in itertools.combinations(neighbors, 2):
                if G.has_edge(n1, n2):
                    fraud_analysis["suspicious_patterns"].add(node)
                    fraud_analysis["risk_scores"][node] = fraud_analysis["risk_scores"].get(node, 0) + 25
                    if node not in fraud_analysis["fraud_details"]:
                        fraud_analysis["fraud_details"][node] = {
                            "risk_factors": [],
                            "total_transactions": 0,
                            "total_amount": node_values.get(node, 0),
                            "connected_accounts": neighbors
                        }
                    fraud_analysis["fraud_details"][node]["risk_factors"].append("Circular pattern")
    
    # 4. Community anomalies (nodes that don't fit their community)
    for i, comm in enumerate(communities):
        if len(comm) > 1:
            comm_subgraph = G.subgraph(comm)
            comm_avg_degree = sum(dict(comm_subgraph.degree()).values()) / len(comm)
            
            for node in comm:
                node_degree = degrees.get(node, 0)
                if node_degree > comm_avg_degree * 2:
                    fraud_analysis["community_anomalies"].add(node)
                    fraud_analysis["risk_scores"][node] = fraud_analysis["risk_scores"].get(node, 0) + 20
                    if node not in fraud_analysis["fraud_details"]:
                        fraud_analysis["fraud_details"][node] = {
                            "risk_factors": [],
                            "total_transactions": 0,
                            "total_amount": node_values.get(node, 0),
                            "connected_accounts": list(G.neighbors(node))
                        }
                    fraud_analysis["fraud_details"][node]["risk_factors"].append("Community anomaly")
    
    # Combine all suspicious nodes
    candidate_nodes = (
        fraud_analysis["high_degree_nodes"] |
        fraud_analysis["high_value_nodes"] |
        fraud_analysis["suspicious_patterns"] |
        fraud_analysis["community_anomalies"]
    )
    
    # Filter by risk score threshold
    high_risk_nodes = {node for node in candidate_nodes if fraud_analysis["risk_scores"].get(node, 0) >= 30}
    
    method_used = "enhanced_classical_heuristic"
    
    # Convert sets to lists for JSON serialization
    serializable_fraud_analysis = {
        "high_degree_nodes": list(fraud_analysis["high_degree_nodes"]),
        "high_value_nodes": list(fraud_analysis["high_value_nodes"]),
        "suspicious_patterns": list(fraud_analysis["suspicious_patterns"]),
        "community_anomalies": list(fraud_analysis["community_anomalies"]),
        "risk_scores": fraud_analysis["risk_scores"],
        "fraud_details": fraud_analysis["fraud_details"]
    }
    
    viz_data = {
        "fraud_analysis": serializable_fraud_analysis,
        "optimization_summary": {
            "total_nodes_analyzed": len(G.nodes()),
            "high_risk_nodes_found": len(high_risk_nodes),
            "risk_distribution": {
                "low": len([s for s in fraud_analysis["risk_scores"].values() if s < 30]),
                "medium": len([s for s in fraud_analysis["risk_scores"].values() if 30 <= s < 60]),
                "high": len([s for s in fraud_analysis["risk_scores"].values() if s >= 60])
            }
        }
    }

    return high_risk_nodes, method_used, viz_data


def save_graph_visualization(G: nx.Graph, fraud_nodes: Iterable[str], output_path: str) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    filename = os.path.basename(output_path)
    if PYVIS_AVAILABLE:
        net = Network(height="700px", width="100%", directed=False)
        fraud_set = set(fraud_nodes)
        for node in G.nodes():
            color = "#ff4d4f" if node in fraud_set else "#52c41a"
            net.add_node(str(node), label=str(node), color=color)
        for u, v, data in G.edges(data=True):
            weight = float(data.get("weight", 1.0))
            net.add_edge(str(u), str(v), value=weight)
        net.save_graph(output_path)
    else:
        # Minimal fallback HTML if pyvis is not available
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("<html><body><h3>Graph visualization unavailable (pyvis missing)</h3></body></html>")
    return f"/static/graphs/{filename}"


