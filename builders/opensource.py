"""
Builders cho Open-Source domain: Document, Person, Organization, Event.
Bao gồm cross-domain cluster và cross-mention edges.
"""

import random
from collections import defaultdict

from constants import NEWS_EVENTS, NEWS_LOCATIONS, NEWS_ACTIONS, MINISTRY_AREAS, VN_PROVINCES
from generators import gen_uuid, gen_mention_name, gen_vn_surname, gen_publish_date, fake
from config import Config


def build_documents(cfg: Config) -> list:
    docs = []
    for _ in range(cfg.n_document):
        event    = random.choice(NEWS_EVENTS)
        location = random.choice(NEWS_LOCATIONS)
        title    = f"{event} tại {location}"
        desc     = f"Bài viết về {title.lower()} với nhiều diễn biến quan trọng."
        docs.append({
            "id":           gen_uuid(),
            "name":         title,
            "label":        "Document",
            "description":  desc,
            "Contents":     desc + " " + fake.text(max_nb_chars=300),
            "publish_date": gen_publish_date(),
            "keyword":      random.sample(NEWS_EVENTS + NEWS_LOCATIONS, k=random.randint(1, 3)),
        })
    return docs


def _make_person_mention(pid: str, name_upper: str, doc_id: str, doc: dict, po_id: str) -> dict:
    """Tạo một Person mention node từ tên đầy đủ uppercase."""
    mention_name = gen_mention_name(name_upper)
    action       = f"{random.choice(NEWS_ACTIONS)} {random.choice(NEWS_LOCATIONS)}"
    return {
        "id":                 pid,
        "name":               mention_name,
        "label":              "Person",
        "doc_id":             doc_id,
        "publish_date":       doc["publish_date"],
        "title":              doc["name"],
        "text":               f"{mention_name} | action: {action}",
        "properties":         {"name": mention_name, "action": action},
        "person_official_id": po_id,  # liên kết ngược lên Person_Official
    }


def build_cross_domain_cluster(netizens: list, documents: list, n_person_target: int) -> tuple:
    """
    identity.md §2: xây chuỗi sao cho 100% Person trong Open-Source đều có Netizen tương ứng.
    Chọn tối đa n_person_target Netizen, mỗi Netizen → 1-2 mention Person + 1 Person_Official.
    Không phải mọi Netizen đều xuất hiện trong Open-Source.

      Netizen → HAS_FACE → Face → FACE_IN → Document
                                            ← MENTIONED_IN ← Person
                                                             ← MENTIONED_IN ← Person_Official

    Side-effect: sets nz["cross_doc_id"] để build_face_in_relations dùng.
    Returns: (persons, person_officials)
    """
    doc_map  = {doc["id"]: doc for doc in documents}
    doc_ids  = list(doc_map)
    n_cross  = min(len(netizens), n_person_target)
    selected = random.sample(netizens, k=n_cross)

    persons, person_officials = [], []
    total_persons = 0

    for nz in selected:
        if total_persons >= n_person_target:
            break

        po_id      = gen_uuid()
        remaining  = n_person_target - total_persons
        n_mentions = random.randint(1, min(2, remaining))
        mention_ids = []
        primary_doc = None

        for i in range(n_mentions):
            doc_id = random.choice(doc_ids)
            pid    = gen_uuid()
            persons.append(_make_person_mention(pid, nz["name"], doc_id, doc_map[doc_id], po_id))
            mention_ids.append(pid)
            if i == 0:
                primary_doc = doc_id

        nz["cross_doc_id"] = primary_doc  # Face FACE_IN trỏ đúng Document này
        total_persons += n_mentions

        person_officials.append({
            "id":          po_id,
            "name":        nz["name"].title(),  # UPPERCASE → Title Case
            "label":       "Person_Official",
            "mention_ids": mention_ids,
        })

    return persons, person_officials


def _distribute_mentions(n_total: int, n_official: int) -> list:
    """Phân bổ n_total mention vào n_official canonical entities (mỗi entity ít nhất 1)."""
    counts = [1] * n_official
    for _ in range(n_total - n_official):
        counts[random.randint(0, n_official - 1)] += 1
    return counts


def _canonical_org_name() -> str:
    k = random.randint(0, 4)
    if k == 0: return f"Tập đoàn {gen_vn_surname()} {gen_vn_surname()} Việt Nam"
    if k == 1: return f"Bộ {random.choice(MINISTRY_AREAS)}"
    if k == 2: return f"UBND {random.choice(VN_PROVINCES)}"
    if k == 3: return f"Liên đoàn {gen_vn_surname()} Việt Nam"
    return     f"Hiệp hội {gen_vn_surname()} {gen_vn_surname()}"


def build_canonical_orgs(cfg: Config, documents: list) -> tuple:
    """
    Mỗi Organization_Official là 1 tổ chức chuẩn; xuất hiện nhiều lần trong
    các Document khác nhau dưới dạng Organization mention. (identity.md §3.1)
    """
    doc_map    = {doc["id"]: doc for doc in documents}
    doc_ids    = list(doc_map)
    n_official = max(1, cfg.n_organization // 3)
    counts     = _distribute_mentions(cfg.n_organization, n_official)

    org_officials, organizations = [], []
    for n_mentions in counts:
        canonical   = _canonical_org_name()
        oo_id       = gen_uuid()
        alias       = "".join(c for c in canonical if c.isupper())[:6] or canonical[:3].upper()
        mention_ids = []

        for _ in range(n_mentions):
            doc_id = random.choice(doc_ids)
            doc    = doc_map[doc_id]
            action = f"{random.choice(NEWS_ACTIONS)} {random.choice(NEWS_LOCATIONS)}"
            oid    = gen_uuid()
            organizations.append({
                "id":              oid,
                "name":            canonical,
                "label":           "Organization",
                "doc_id":          doc_id,
                "publish_date":    doc["publish_date"],
                "title":           doc["name"],
                "text":            f"{canonical} | alias: {alias} | action: {action}",
                "properties":      {"name": canonical, "alias": alias, "action": action},
                "org_official_id": oo_id,
            })
            mention_ids.append(oid)

        org_officials.append({
            "id":          oo_id,
            "name":        canonical,
            "label":       "Organization_Official",
            "mention_ids": mention_ids,
        })

    return org_officials, organizations


def _canonical_event_name() -> str:
    return f"{random.choice(NEWS_EVENTS)} {random.randint(2010, 2025)}"


def build_canonical_events(cfg: Config, documents: list) -> tuple:
    """Tương tự build_canonical_orgs nhưng cho Event. (identity.md §3.1)"""
    doc_map    = {doc["id"]: doc for doc in documents}
    doc_ids    = list(doc_map)
    n_official = max(1, cfg.n_event // 3)
    counts     = _distribute_mentions(cfg.n_event, n_official)

    event_officials, events = [], []
    for n_mentions in counts:
        canonical   = _canonical_event_name()
        eo_id       = gen_uuid()
        location    = random.choice(NEWS_LOCATIONS)
        date_str    = f"tháng {random.randint(1,12)} năm {canonical.split()[-1]}"
        mention_ids = []

        for _ in range(n_mentions):
            doc_id = random.choice(doc_ids)
            doc    = doc_map[doc_id]
            eid    = gen_uuid()
            events.append({
                "id":                eid,
                "name":              canonical,
                "label":             "Event",
                "doc_id":            doc_id,
                "publish_date":      doc["publish_date"],
                "title":             doc["name"],
                "text":              f"{canonical} | summary: {canonical} | date: {date_str} | location: {location}",
                "properties":        {"summary": canonical, "date": date_str, "location": location, "name": canonical},
                "event_official_id": eo_id,
            })
            mention_ids.append(eid)

        event_officials.append({
            "id":          eo_id,
            "name":        canonical,
            "label":       "Event_Official",
            "mention_ids": mention_ids,
        })

    return event_officials, events


def build_face_in_relations(faces: list, documents: list, netizens: list) -> list:
    """
    Face FACE_IN Document.
    Cross-domain: dùng đúng Document chứa Person mention (identity.md §2).
    Non-cross-domain: random.
    """
    netizen_cross_doc = {nz["id"]: nz["cross_doc_id"] for nz in netizens if nz["cross_doc_id"]}
    doc_ids = [doc["id"] for doc in documents]
    result  = []
    for face in faces:
        doc_id = netizen_cross_doc.get(face["netizen_id"]) or random.choice(doc_ids)
        result.append({
            "face_id": face["id"],
            "doc_id":  doc_id,
            "score":   round(random.uniform(0.60, 1.00), 4),
        })
    return result


def build_cross_mentions(
    persons, organizations, events,
    person_officials, org_officials, event_officials,
    documents,
) -> dict:
    """
    Sinh các MENTIONED_IN cross-entity theo schema §2.1.
    KHÔNG bao gồm *_Official → base entity (xử lý riêng qua mention_ids).
    """
    # Index entities by document for within-doc co-occurrence
    doc_persons = defaultdict(list)
    doc_orgs    = defaultdict(list)
    doc_events  = defaultdict(list)
    for p in persons:       doc_persons[p["doc_id"]].append(p["id"])
    for o in organizations: doc_orgs[o["doc_id"]].append(o["id"])
    for e in events:        doc_events[e["doc_id"]].append(e["id"])

    doc_ids    = [doc["id"] for doc in documents]
    person_ids = [p["id"]   for p  in persons]
    org_ids    = [o["id"]   for o  in organizations]
    event_ids  = [e["id"]   for e  in events]
    oo_ids     = [o["id"]   for o  in org_officials]

    edges: dict = defaultdict(list)

    def add(rel: str, src: str, tgt: str) -> None:
        if src != tgt:
            edges[rel].append({"from_id": src, "to_id": tgt})

    def pick(lst: list, k: int = 1) -> list:
        return random.sample(lst, k=min(k, len(lst))) if lst else []

    # ── Within-document co-occurrence ─────────────────────────────────────────
    for doc_id in doc_ids:
        ps = doc_persons.get(doc_id, [])
        os = doc_orgs.get(doc_id, [])
        es = doc_events.get(doc_id, [])

        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                if random.random() < 0.35:
                    add("Event_MENTIONED_IN_Event", es[i], es[j])

        for eid in es:
            for pid in pick(ps, 2): add("Event_MENTIONED_IN_Person",       eid, pid)
            for oid in pick(os, 2): add("Event_MENTIONED_IN_Organization", eid, oid)

        for oid in os:
            for pid  in pick(ps, 1):                           add("Organization_MENTIONED_IN_Person",       oid, pid)
            for eid  in pick(es, 1):                           add("Organization_MENTIONED_IN_Event",        oid, eid)
            for oid2 in pick([o for o in os if o != oid], 1): add("Organization_MENTIONED_IN_Organization", oid, oid2)

        for pid in ps:
            for eid  in pick(es, 1):                           add("Person_MENTIONED_IN_Event",  pid, eid)
            for pid2 in pick([p for p in ps if p != pid], 1): add("Person_MENTIONED_IN_Person", pid, pid2)

    # ── Person → Organization_Official ───────────────────────────────────────
    sample_size = min(len(person_ids), max(1, len(person_ids) // 5))
    for pid in random.sample(person_ids, k=sample_size):
        for oo_id in pick(oo_ids, 1):
            add("Person_MENTIONED_IN_OrgOfficial", pid, oo_id)

    # ── *_Official secondary links ─────────────────────────────────────────────
    for po in person_officials:
        for eid in pick(event_ids, 1): add("PersonOfficial_MENTIONED_IN_Event",        po["id"], eid)
        for did in pick(doc_ids,   1): add("PersonOfficial_MENTIONED_IN_Document",     po["id"], did)
        for oid in pick(org_ids,   1): add("PersonOfficial_MENTIONED_IN_Organization", po["id"], oid)

    for oo in org_officials:
        other_oo = [o for o in oo_ids if o != oo["id"]]
        for oo2 in pick(other_oo,  1): add("OrgOfficial_MENTIONED_IN_OrgOfficial", oo["id"], oo2)
        for did in pick(doc_ids,   1): add("OrgOfficial_MENTIONED_IN_Document",    oo["id"], did)
        for eid in pick(event_ids, 1): add("OrgOfficial_MENTIONED_IN_Event",       oo["id"], eid)

    for eo in event_officials:
        for oid in pick(org_ids,    1): add("EventOfficial_MENTIONED_IN_Organization", eo["id"], oid)
        for did in pick(doc_ids,    1): add("EventOfficial_MENTIONED_IN_Document",     eo["id"], did)
        for pid in pick(person_ids, 1): add("EventOfficial_MENTIONED_IN_Person",       eo["id"], pid)

    return dict(edges)
