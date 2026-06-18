"""
Neo4j writer: tạo constraints, nodes, relationships cho toàn bộ schema.
"""

from builders.restricted import collect_family_rels


def _batch_run(session, cypher: str, rows: list, batch_size: int = 500) -> None:
    for i in range(0, len(rows), batch_size):
        session.run(cypher, {"batch": rows[i:i + batch_size]})


def _merge_cypher(src_label: str, tgt_label: str) -> str:
    return (
        f"UNWIND $batch AS r "
        f"MATCH (a:{src_label} {{id: r.from_id}}),(b:{tgt_label} {{id: r.to_id}}) "
        f"MERGE (a)-[:MENTIONED_IN]->(b)"
    )


CROSS_LABEL_MAP = {
    "Event_MENTIONED_IN_Event":                   ("Event",                 "Event"),
    "Event_MENTIONED_IN_Person":                  ("Event",                 "Person"),
    "Event_MENTIONED_IN_Organization":            ("Event",                 "Organization"),
    "Organization_MENTIONED_IN_Person":           ("Organization",          "Person"),
    "Organization_MENTIONED_IN_Event":            ("Organization",          "Event"),
    "Organization_MENTIONED_IN_Organization":     ("Organization",          "Organization"),
    "Person_MENTIONED_IN_Event":                  ("Person",                "Event"),
    "Person_MENTIONED_IN_Person":                 ("Person",                "Person"),
    "Person_MENTIONED_IN_OrgOfficial":            ("Person",                "Organization_Official"),
    "PersonOfficial_MENTIONED_IN_Event":          ("Person_Official",       "Event"),
    "PersonOfficial_MENTIONED_IN_Document":       ("Person_Official",       "Document"),
    "PersonOfficial_MENTIONED_IN_Organization":   ("Person_Official",       "Organization"),
    "OrgOfficial_MENTIONED_IN_OrgOfficial":       ("Organization_Official", "Organization_Official"),
    "OrgOfficial_MENTIONED_IN_Document":          ("Organization_Official", "Document"),
    "OrgOfficial_MENTIONED_IN_Event":             ("Organization_Official", "Event"),
    "EventOfficial_MENTIONED_IN_Organization":    ("Event_Official",        "Organization"),
    "EventOfficial_MENTIONED_IN_Document":        ("Event_Official",        "Document"),
    "EventOfficial_MENTIONED_IN_Person":          ("Event_Official",        "Person"),
}


def write_neo4j(driver, *, netizens, vehicles, phones, faces, facebooks, citizens,
                companies, phone_contacts, documents, persons, organizations, events,
                person_officials, org_officials, event_officials, face_in_rels,
                cross_mentions):

    with driver.session() as session:

        # ── Schema ────────────────────────────────────────────────────────────
        print("  Constraints + Entity index...")
        constraints = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Netizen)               REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Face)                  REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Vehicle)               REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Phone)                 REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Facebook)              REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Citizen)               REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Company)               REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Person)                REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Organization)          REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Event)                 REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Document)              REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Person_Official)       REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Organization_Official) REQUIRE n.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Event_Official)        REQUIRE n.id IS UNIQUE",
        ]
        for constraint in constraints:
            session.run(constraint)
        session.run("CREATE INDEX entity_id IF NOT EXISTS FOR (n:Entity) ON (n.id)")

        def merge_nodes(label: str, extra_labels: list, rows: list) -> None:
            all_labels = ":".join([label] + extra_labels)
            _batch_run(session,
                f"UNWIND $batch AS r MERGE (n:{all_labels} {{id: r.id}}) SET n.name = r.name",
                rows)

        # ── Nodes ─────────────────────────────────────────────────────────────
        print(f"  Nodes: Netizen={len(netizens)} Face={len(faces)} Vehicle={len(vehicles)}"
              f" Phone={len(phones)} Facebook={len(facebooks)} Citizen={len(citizens)}"
              f" Company={len(companies)} Doc={len(documents)} Person={len(persons)}"
              f" Org={len(organizations)} Event={len(events)}")

        # Netizen.name = CCCD (số định danh) — identity.md §3
        merge_nodes("Netizen",              [],         [{"id": nz["id"], "name": nz["cccd"]} for nz in netizens])
        merge_nodes("Face",          ["Entity"],        [{"id": f["id"],  "name": f["name"]}  for f  in faces])
        merge_nodes("Vehicle",              [],         [{"id": v["id"],  "name": v["plate"]}  for v  in vehicles])
        merge_nodes("Phone",                [],         [{"id": p["id"],  "name": p["name"]}   for p  in phones])
        merge_nodes("Citizen",              [],         [{"id": c["id"],  "name": c["name"]}   for c  in citizens])
        merge_nodes("Company",              [],         [{"id": c["id"],  "name": c["name"]}   for c  in companies])
        merge_nodes("Document",      ["Entity"],        [{"id": d["id"],  "name": d["name"]}   for d  in documents])
        merge_nodes("Person",        ["Entity"],        [{"id": p["id"],  "name": p["name"]}   for p  in persons])
        merge_nodes("Organization",  ["Entity"],        [{"id": o["id"],  "name": o["name"]}   for o  in organizations])
        merge_nodes("Event",         ["Entity"],        [{"id": e["id"],  "name": e["name"]}   for e  in events])
        merge_nodes("Person_Official",       ["Entity"], [{"id": p["id"], "name": p["name"]}   for p  in person_officials])
        merge_nodes("Organization_Official", ["Entity"], [{"id": o["id"], "name": o["name"]}   for o  in org_officials])
        merge_nodes("Event_Official",        ["Entity"], [{"id": e["id"], "name": e["name"]}   for e  in event_officials])
        _batch_run(session,
            "UNWIND $batch AS r MERGE (fb:Facebook {id: r.id}) SET fb.name = r.name, fb.label = 'Facebook'",
            [{"id": fb["id"], "name": fb["name"]} for fb in facebooks])

        # ── Netizen → Restricted rels ─────────────────────────────────────────
        print("  HAS_* restricted rels...")

        def netizen_has_rel(rel: str, src_key: str, tgt_key: str, items: list, tgt_label: str) -> None:
            _batch_run(session,
                f"UNWIND $batch AS r MATCH (a:Netizen {{id: r.aid}}),(b:{tgt_label} {{id: r.bid}}) MERGE (a)-[:{rel}]->(b)",
                [{"aid": item[src_key], "bid": item[tgt_key]} for item in items])

        netizen_has_rel("HAS_FACE",     "netizen_id",       "id", faces,     "Face")
        netizen_has_rel("HAS_VEHICLE",  "owner_netizen_id", "id", vehicles,  "Vehicle")
        netizen_has_rel("HAS_PHONE",    "owner_netizen_id", "id", phones,    "Phone")
        netizen_has_rel("HAS_FACEBOOK", "netizen_id",       "id", facebooks, "Facebook")
        netizen_has_rel("HAS_CITIZEN",  "netizen_id",       "id", citizens,  "Citizen")

        # ── Family rels ───────────────────────────────────────────────────────
        print("  Family rels...")
        for rel, pairs in collect_family_rels(netizens).items():
            if pairs:
                _batch_run(session,
                    f"UNWIND $batch AS r MATCH (a:Netizen {{id: r.aid}}),(b:Netizen {{id: r.bid}}) MERGE (a)-[:{rel}]->(b)",
                    pairs)

        # ── Phone contacts + Company rels ─────────────────────────────────────
        print("  Phone frequentContact + Company rels...")
        _batch_run(session,
            "UNWIND $batch AS r MATCH (a:Phone {id: r.aid}),(b:Phone {id: r.bid}) MERGE (a)-[:frequentContact]->(b)",
            [{"aid": c["from_id"], "bid": c["to_id"]} for c in phone_contacts])

        company_phones    = [{"cid": c["id"], "pid": pid} for c in companies for pid in c["phone_ids"]]
        company_rep_links = [{"cid": c["id"], "nid": c["rep_netizen_id"]} for c in companies if c["rep_netizen_id"]]
        if company_phones:
            _batch_run(session,
                "UNWIND $batch AS r MATCH (c:Company {id: r.cid}),(p:Phone {id: r.pid}) MERGE (c)-[:HAS_COMPANY]->(p)",
                company_phones)
        if company_rep_links:
            _batch_run(session,
                "UNWIND $batch AS r MATCH (c:Company {id: r.cid}),(n:Netizen {id: r.nid}) MERGE (c)-[:HAS_COMPANYREPRESENTATIVE]->(n)",
                company_rep_links)

        # ── Base MENTIONED_IN (P/O/E → own Document) ─────────────────────────
        print("  Base MENTIONED_IN (P/O/E → Document)...")
        _batch_run(session, _merge_cypher("Person",       "Document"), [{"from_id": p["id"], "to_id": p["doc_id"]} for p in persons])
        _batch_run(session, _merge_cypher("Organization", "Document"), [{"from_id": o["id"], "to_id": o["doc_id"]} for o in organizations])
        _batch_run(session, _merge_cypher("Event",        "Document"), [{"from_id": e["id"], "to_id": e["doc_id"]} for e in events])

        # ── *_Official → ALL their mentions (identity.md §3.1) ───────────────
        print("  *_Official → all mentions (MENTIONED_IN)...")
        _batch_run(session, _merge_cypher("Person_Official",       "Person"),
                   [{"from_id": po["id"], "to_id": pid} for po in person_officials for pid in po["mention_ids"]])
        _batch_run(session, _merge_cypher("Organization_Official", "Organization"),
                   [{"from_id": oo["id"], "to_id": oid} for oo in org_officials    for oid in oo["mention_ids"]])
        _batch_run(session, _merge_cypher("Event_Official",        "Event"),
                   [{"from_id": eo["id"], "to_id": eid} for eo in event_officials  for eid in eo["mention_ids"]])

        # ── Cross MENTIONED_IN ────────────────────────────────────────────────
        total_cross = sum(len(v) for v in cross_mentions.values())
        print(f"  Cross MENTIONED_IN ({total_cross} edges)...")
        for key, (src_label, tgt_label) in CROSS_LABEL_MAP.items():
            pairs = cross_mentions.get(key, [])
            if pairs:
                _batch_run(session, _merge_cypher(src_label, tgt_label), pairs)

        # ── Face FACE_IN Document ─────────────────────────────────────────────
        print(f"  Face FACE_IN Document ({len(face_in_rels)})...")
        _batch_run(session,
            "UNWIND $batch AS r MATCH (f:Face {id: r.fid}),(d:Document {id: r.did}) "
            "MERGE (f)-[:FACE_IN {score: r.score}]->(d)",
            [{"fid": r["face_id"], "did": r["doc_id"], "score": r["score"]} for r in face_in_rels])

    print("  Neo4j done.")
