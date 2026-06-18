"""
Elasticsearch writer: build ES actions cho từng entity type + bulk index.
"""

import random

from elasticsearch import Elasticsearch, helpers

from generators import dob_display


# ── Per-entity action builders ────────────────────────────────────────────────

def _es_netizen(nz: dict) -> dict:
    props = {
        "fullName_s_srcha":              nz["name"],
        "identityId_s_srcha":            nz["cccd"],
        "nationalId_s_srcha":            nz["cmnd"],
        "dateOfBirth_dt_srcha":          nz["dob"],
        "socialInsuranceNumber_s_srcha": nz["social_ins"],
        "healthInsuranceNumber_s_srcha": nz["health_ins"],
        "taxCode_s_srcha":               nz["tax"],
        "phone_s_srcha":                 ",".join(nz["phones"]),
    }
    if nz["face_id"]:
        props["face_id"] = nz["face_id"]
    props.update(nz["family_props"])

    text_tokens = (
        [nz["name"], dob_display(nz["dob"]), nz["cccd"], nz["cmnd"]]
        + nz["phones"]
        + [nz["social_ins"], nz["health_ins"], nz["tax"]]
        + list(nz["family_props"].values())
    )
    return {
        "_index": "netizen-idx-fs-prod",
        "_id":    nz["id"],
        "_source": {
            "id": nz["id"], "entity": "Netizen", "classify": 2,
            "name": nz["name"], "properties": props,
            "text": " ".join(str(t) for t in text_tokens),
        },
    }


def _es_citizen(c: dict) -> dict:
    props = {
        "fullName_s_srcha":                           c["name"],
        "identityID_s_srcha":                         c["cccd"],
        "Residential[0].residentialDistrict_s_srcha": c["district"],
        "Residential[0].residentialCountry_s_srcha":  "Việt Nam",
        "Address[0].addressCommune_s_srcha":           c["commune"],
        "maritialStatus_s_srcha":                     c["marital"],
        "ethnicity_s_srcha":                          c["ethnicity"],
    }
    return {
        "_index": "citizen-idx-fs-prod",
        "_id":    c["id"],
        "_source": {
            "id": c["id"], "entity": "Citizen", "name": c["name"],
            "properties": props,
            "text": f"{c['name']} {c['cccd']} {c['district']} {c['commune']} {c['marital']} {c['ethnicity']}",
        },
    }


def _es_vehicle(v: dict) -> dict:
    props = {
        "licencePlateNumber_s_srcha":          v["plate"],
        "vehicleType_s_srcha":                 v["vehicle_type"],
        "carBrand_s_srcha":                    v["brand"],
        "licensePlateIssueDate_dt_srcha":       v["issue_date"],
        "firstLicensePlateIssueDate_dt_srcha":  v["issue_date"],
        "status_s_srcha":                      "01",
        "address_s_srcha":                     v["address"],
        "color_s_srcha":                       v["color"],
        "engineNumber_s_srcha":                v["engine"],
        "VINNumber_s_srcha":                   v["vin"],
        "certificateOfOriginPlace_s_srcha":    "Doanh nghiệp sản xuất phương tiện",
        "owner_s_auto_srcha":                  f"{v['owner_name']} {v['birth_year']}",
        "identityId_s_srcha":                  v["cccd"],
    }
    short_date = v["issue_date"].split("T")[0]
    return {
        "_index": "vehicle-idx-fs-prod",
        "_id":    v["id"],
        "_source": {
            "id": v["id"], "entity": "Vehicle", "name": v["plate"], "classify": 1,
            "properties": props,
            "text": (f"{v['plate']} {v['owner_name']} {v['birth_year']} {v['address']} "
                     f"{v['brand']} {v['color']} {v['engine']} {short_date} 01 {v['vin']} {v['vehicle_type']}"),
        },
    }


def _es_face(f: dict) -> dict:
    return {
        "_index": "face-idx-fs-prod",
        "_id":    f["id"],
        "_source": {"id": f["id"], "name": f["name"], "label": "Face"},
    }


def _es_facebook(fb: dict) -> dict:
    locale = "N/A" if random.random() < 0.8 else "vi_VN"
    props  = {
        "fBId_s_srcha":          fb["fb_platform_id"],
        "fullName_s_auto_srcha": fb["name"],
        "gender_s_srcha":        fb["gender"],
        "locale_s_unsrcha":      locale,
        "phone_s_srcha":         fb["phone"],
    }
    return {
        "_index": "facebook-idx-fs-prod",
        "_id":    fb["id"],
        "_source": {
            "id": fb["id"], "entity": "Facebook", "name": fb["name"], "classify": 0,
            "properties": props,
            "text": f"{fb['fb_platform_id']} {fb['name']} {fb['gender']} {locale} {fb['phone']}",
        },
    }


def _es_company(c: dict) -> dict:
    props = {
        "taxCode":                   c["tax"],
        "companyCode":               c["tax"],
        "companyName":               c["name"],
        "companyForeignName":        c["name"],
        "directorName":              c["director"],
        "accountantName":            c["accountant"],
        "address":                   c["address"],
        "communeName":               c["commune"],
        "districtName":              c["district"],
        "provinceName":              c["province"],
        "registrationDate":          c["reg_date"],
        "createdDate":               c["created_date"],
        "status":                    c["status"],
        "totalCapital":              c["capital"],
        "otherCapital":              c["capital"],
        "stateBudgetCapital":        "0",
        "sector":                    c["sector"],
        "type":                      c["type"],
        "foreignInvestedEnterprise": "0",
        "registrationPlace":         f"Cục Thuế {c['province']}",
    }
    return {
        "_index": "company-idx-fs-prod",
        "_id":    c["id"],
        "_source": {
            "id": c["id"], "entity": "Company", "name": c["name"], "classify": 0,
            "properties": props,
            "text": f"{c['tax']} {c['director']} {c['accountant']} {c['address']} {c['name']} {c['sector']} {c['status']}",
        },
    }


def _es_document(d: dict) -> dict:
    return {
        "_index": "document-idx-fs-prod",
        "_id":    d["id"],
        "_source": {
            "id": d["id"], "name": d["name"], "label": "Document",
            "description": d["description"], "Contents": d["Contents"],
            "publish_date": d["publish_date"], "keyword": d["keyword"],
        },
    }


def _es_mention_node(label: str, index: str, item: dict) -> dict:
    """Person, Organization, Event — chia sẻ cùng cấu trúc ES doc."""
    return {
        "_index": index,
        "_id":    item["id"],
        "_source": {
            "id":           item["id"],
            "label":        label,
            "name":         item["name"],
            "doc_id":       item["doc_id"],
            "publish_date": item["publish_date"],
            "title":        item["title"],
            "text":         item["text"],
            "properties":   item["properties"],
        },
    }


# ── Main builder + writer ─────────────────────────────────────────────────────

def build_es_actions(netizens, vehicles, faces, facebooks, citizens,
                     companies, documents, persons, organizations, events) -> list:
    actions = []
    actions += [_es_netizen(nz)  for nz in netizens]
    actions += [_es_citizen(c)   for c  in citizens]
    actions += [_es_vehicle(v)   for v  in vehicles]
    actions += [_es_face(f)      for f  in faces]
    actions += [_es_facebook(fb) for fb in facebooks]
    actions += [_es_company(c)   for c  in companies]
    actions += [_es_document(d)  for d  in documents]
    actions += [_es_mention_node("Person",       "person-idx-fs-prod",       p) for p in persons]
    actions += [_es_mention_node("Organization", "organization-idx-fs-prod", o) for o in organizations]
    actions += [_es_mention_node("Event",        "event-idx-fs-prod",        e) for e in events]
    return actions


def write_elasticsearch(es: Elasticsearch, actions: list) -> None:
    print(f"  Bulk indexing {len(actions)} docs...")
    ok, failed = helpers.bulk(es, actions, raise_on_error=False, chunk_size=500)
    print(f"  ES: {ok} indexed, {len(failed)} failed")
    for err in failed[:5]:
        print(f"    {err}")
