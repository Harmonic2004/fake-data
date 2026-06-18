#!/usr/bin/env python3
"""
Vietnamese fake-data seeder for Neo4j + Elasticsearch.

Usage:
  python generate_data.py                  # full dataset
  python generate_data.py --small          # quick test (~50 of each)
  python generate_data.py --dry-run        # generate only, no DB writes
  python generate_data.py --es-only        # skip Neo4j
  python generate_data.py --neo4j-only     # skip Elasticsearch
"""

import argparse

from neo4j import GraphDatabase
from elasticsearch import Elasticsearch

from config import Config, SMALL_CONFIG
from builders.restricted import (
    build_netizens, build_vehicles, build_phones,
    build_faces, build_facebooks, build_citizens,
    assign_family_relations, enrich_netizen_family_props,
    build_phone_contacts, build_companies,
    collect_family_rels,
)
from builders.opensource import (
    build_documents, build_cross_domain_cluster,
    build_canonical_orgs, build_canonical_events,
    build_face_in_relations, build_cross_mentions,
)
from writers.neo4j import write_neo4j
from writers.elasticsearch import build_es_actions, write_elasticsearch


def main():
    ap = argparse.ArgumentParser(description="Seed fake Vietnamese data into Neo4j + ES")
    ap.add_argument("--small",      action="store_true")
    ap.add_argument("--dry-run",    action="store_true")
    ap.add_argument("--es-only",    action="store_true")
    ap.add_argument("--neo4j-only", action="store_true")
    ap.add_argument("--neo4j-uri",  default="bolt://localhost:7687")
    ap.add_argument("--neo4j-user", default="neo4j")
    ap.add_argument("--neo4j-pass", default="password123")
    ap.add_argument("--es-host",    default="http://localhost:9200")
    args = ap.parse_args()

    cfg = SMALL_CONFIG if args.small else Config()
    cfg.neo4j_uri  = args.neo4j_uri
    cfg.neo4j_user = args.neo4j_user
    cfg.neo4j_pass = args.neo4j_pass
    cfg.es_host    = args.es_host

    print(f"Config: netizen={cfg.n_netizen}, person={cfg.n_person}, org={cfg.n_organization}, "
          f"event={cfg.n_event}, doc={cfg.n_document}, company={cfg.n_company}, "
          f"cross_domain=100% (mọi Person trong Open-Source có Netizen tương ứng)")

    # ── 1. Build in memory ───────────────────────────────────────────────────
    print("\n[1/3] Generating data...")

    netizens  = build_netizens(cfg)
    vehicles  = build_vehicles(cfg, netizens)
    phones    = build_phones(netizens)
    faces     = build_faces(cfg, netizens)
    facebooks = build_facebooks(cfg, netizens)
    citizens  = build_citizens(cfg, netizens)

    assign_family_relations(netizens)
    enrich_netizen_family_props(netizens)

    phone_contacts = build_phone_contacts(phones)
    companies      = build_companies(cfg, netizens, phones)
    documents      = build_documents(cfg)

    # Cross-domain (identity.md §2): 100% Person trong Open-Source có Netizen tương ứng
    persons, person_officials = build_cross_domain_cluster(netizens, documents, cfg.n_person)

    org_officials, organizations = build_canonical_orgs(cfg, documents)
    event_officials, events      = build_canonical_events(cfg, documents)

    face_in_rels   = build_face_in_relations(faces, documents, netizens)
    cross_mentions = build_cross_mentions(
        persons, organizations, events,
        person_officials, org_officials, event_officials,
        documents,
    )

    n_cross_nz  = sum(1 for nz in netizens if nz["cross_doc_id"])
    fam_total   = sum(len(v) for v in collect_family_rels(netizens).values())
    cross_total = sum(len(v) for v in cross_mentions.values())

    print(f"  Netizen={len(netizens)} ({n_cross_nz} có Open-Source), Vehicle={len(vehicles)}, "
          f"Phone={len(phones)}, Face={len(faces)}, Facebook={len(facebooks)}, Citizen={len(citizens)}")
    print(f"  Company={len(companies)}, Document={len(documents)}")
    print(f"  Person={len(persons)} (100% cross-domain, {n_cross_nz} Netizen có Open-Source), "
          f"Person_Official={len(person_officials)}")
    print(f"  Org={len(organizations)}, Org_Official={len(org_officials)}, "
          f"Event={len(events)}, Event_Official={len(event_officials)}")
    print(f"  Family edges={fam_total}, FaceInDoc={len(face_in_rels)}, "
          f"Cross MENTIONED_IN={cross_total}")

    if args.dry_run:
        print("\n--dry-run: no DB writes.")
        return

    # ── 2. Neo4j ─────────────────────────────────────────────────────────────
    if not args.es_only:
        print("\n[2/3] Writing to Neo4j...")
        driver = GraphDatabase.driver(cfg.neo4j_uri, auth=(cfg.neo4j_user, cfg.neo4j_pass))
        try:
            write_neo4j(
                driver,
                netizens=netizens,           vehicles=vehicles,       phones=phones,
                faces=faces,                 facebooks=facebooks,      citizens=citizens,
                companies=companies,         phone_contacts=phone_contacts,
                documents=documents,         persons=persons,          organizations=organizations,
                events=events,               person_officials=person_officials,
                org_officials=org_officials, event_officials=event_officials,
                face_in_rels=face_in_rels,   cross_mentions=cross_mentions,
            )
        finally:
            driver.close()
    else:
        print("\n[2/3] Neo4j skipped.")

    # ── 3. Elasticsearch ──────────────────────────────────────────────────────
    if not args.neo4j_only:
        print("\n[3/3] Writing to Elasticsearch...")
        es = Elasticsearch(cfg.es_host, request_timeout=120)
        write_elasticsearch(es, build_es_actions(
            netizens, vehicles, faces, facebooks, citizens,
            companies, documents, persons, organizations, events,
        ))
    else:
        print("\n[3/3] ES skipped.")

    print("\nDone!")


if __name__ == "__main__":
    main()
