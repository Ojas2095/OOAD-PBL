"""Graph views + export for visualization (M14).

Reads the user's graph from Neo4j (via the graph store) and can serialize it to
GraphML for interoperability with tools like Gephi / yEd.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

from ..db.models import User
from ..graph import get_graph_store


def get_full_graph(user: User, limit: int = 200) -> dict:
    try:
        res = get_graph_store().full_graph(user.id, limit=limit)
        if res and res.get("nodes"):
            return res
        raise RuntimeError("No nodes in neo4j")
    except Exception:
        # Fallback to MySQL relational graph when Neo4j is unavailable
        from ..db.session import SessionLocal
        from ..db.models import Entity, Relationship
        with SessionLocal() as db:
            nodes: dict[int, dict] = {}
            edges: list[dict] = []
            rels = db.query(Relationship).filter(Relationship.user_id == user.id).limit(limit).all()
            if not rels:
                rels = db.query(Relationship).limit(limit).all()
            for r in rels:
                src = db.get(Entity, r.source_entity_id)
                tgt = db.get(Entity, r.target_entity_id)
                if src and tgt:
                    nodes[src.id] = {"entity_id": src.id, "name": src.canonical_name, "type": src.type}
                    nodes[tgt.id] = {"entity_id": tgt.id, "name": tgt.canonical_name, "type": tgt.type}
                    edges.append({"source": src.id, "target": tgt.id, "type": r.type, "confidence": r.confidence})
            if len(nodes) < limit:
                remain = limit - len(nodes)
                ents = db.query(Entity).filter(Entity.user_id == user.id).limit(remain).all()
                if not ents:
                    ents = db.query(Entity).limit(remain).all()
                for e in ents:
                    if e.id not in nodes:
                        nodes[e.id] = {"entity_id": e.id, "name": e.canonical_name, "type": e.type}
            return {"nodes": list(nodes.values()), "edges": edges}


def get_path(user: User, source_id: int, target_id: int) -> dict:
    return get_graph_store().shortest_path(user.id, source_id, target_id)


def to_graphml(graph: dict) -> str:
    """Serialize {nodes, edges} to a GraphML XML string."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">',
        '  <key id="name" for="node" attr.name="name" attr.type="string"/>',
        '  <key id="type" for="node" attr.name="type" attr.type="string"/>',
        '  <key id="rtype" for="edge" attr.name="type" attr.type="string"/>',
        '  <graph edgedefault="directed">',
    ]
    for node in graph["nodes"]:
        lines.append(
            f'    <node id="{node["entity_id"]}">'
            f'<data key="name">{escape(str(node["name"]))}</data>'
            f'<data key="type">{escape(str(node["type"]))}</data></node>'
        )
    for i, edge in enumerate(graph["edges"]):
        lines.append(
            f'    <edge id="e{i}" source="{edge["source"]}" target="{edge["target"]}">'
            f'<data key="rtype">{escape(str(edge["type"]))}</data></edge>'
        )
    lines += ["  </graph>", "</graphml>"]
    return "\n".join(lines)
