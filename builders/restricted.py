"""
Builders cho Restricted domain: Netizen, Vehicle, Phone, Face, Facebook, Citizen, Company.
Bao gồm logic quan hệ gia đình và helper _collect_family_rels.
"""

import random

from config import Config
from constants import (
    VN_PROVINCE_CODES, VN_DISTRICTS, VN_COMMUNES, VN_PROVINCES,
    ETHNIC_GROUPS, MARITAL_STATUS, VEHICLE_TYPES, CAR_BRANDS, COLORS,
    COMPANY_PREFIXES, COMPANY_SUFFIXES, COMPANY_TYPES, COMPANY_STATUSES, SECTORS,
)
from generators import (
    gen_uuid, gen_cccd, gen_cmnd, gen_si, gen_hi, gen_tax, gen_fb_id,
    gen_phone, gen_plate, gen_engine, gen_vin, gen_iso_date, gen_dob_iso,
    gen_address, gen_vn_name, gen_vn_name_upper,
)


def build_netizens(cfg: Config) -> list:
    result = []
    for _ in range(cfg.n_netizen):
        gender     = random.choice([0, 1])
        birth_year = random.randint(1955, 2005)
        prov_code  = random.choice(VN_PROVINCE_CODES)
        si         = gen_si()
        n_phones   = random.randint(cfg.phone_per_netizen_min, cfg.phone_per_netizen_max)
        result.append({
            "id":         gen_uuid(),
            "name":       gen_vn_name_upper(gender),  # UPPERCASE (dữ liệu định danh)
            "gender":     gender,
            "birth_year": birth_year,
            "prov_code":  prov_code,
            "cccd":       gen_cccd(prov_code, gender, birth_year),
            "cmnd":       gen_cmnd(),
            "dob":        gen_dob_iso(birth_year),
            "phones":     [gen_phone() for _ in range(n_phones)],
            "social_ins": si,
            "health_ins": gen_hi(si),
            "tax":        gen_tax(),
            # Filled later by other builders
            "face_id":          None,
            "phone_node_ids":   [],
            "vehicle_ids":      [],
            "facebook_id":      None,
            "citizen_id":       None,
            "cross_doc_id":     None,   # set khi Netizen xuất hiện trong Open-Source
            # Family indices (trỏ vào vị trí trong list netizens)
            "idx_father":       None,
            "idx_mother":       None,
            "idx_couple":       None,
            "idx_householder":  None,
            "idx_coparents":    [],
            "idx_representative": None,
            "idx_children":     [],
            "family_props":     {},
        })
    return result


def build_vehicles(cfg: Config, netizens: list) -> list:
    vehicles = []
    for nz in netizens:
        n_vehicles = random.randint(cfg.vehicle_per_netizen_min, cfg.vehicle_per_netizen_max)
        for _ in range(n_vehicles):
            plate      = gen_plate()
            issue_year = min(2024, max(nz["birth_year"] + 18, random.randint(1995, 2024)))
            issue_date = gen_iso_date(issue_year, min(2024, issue_year + 5))
            vid        = gen_uuid()
            vehicles.append({
                "id":               vid,
                "name":             plate,
                "entity":           "Vehicle",
                "classify":         1,
                "owner_netizen_id": nz["id"],
                "owner_name":       nz["name"],
                "birth_year":       nz["birth_year"],
                "cccd":             nz["cccd"],
                "plate":            plate,
                "vehicle_type":     random.choice(VEHICLE_TYPES),
                "brand":            random.choice(CAR_BRANDS),
                "issue_date":       issue_date,
                "address":          gen_address(),
                "color":            random.choice(COLORS),
                "engine":           gen_engine(),
                "vin":              gen_vin(),
            })
            nz["vehicle_ids"].append(vid)
    return vehicles


def build_phones(netizens: list) -> list:
    phones = []
    seen   = set()
    for nz in netizens:
        for raw_number in nz["phones"]:
            number = raw_number
            while number in seen:
                number = gen_phone()
            seen.add(number)
            phones.append({"id": number, "name": number, "owner_netizen_id": nz["id"]})
            nz["phone_node_ids"].append(number)
    return phones


def build_faces(cfg: Config, netizens: list) -> list:
    faces = []
    for nz in netizens:
        if random.random() < cfg.p_face:
            fid = gen_uuid()
            faces.append({
                "id":         fid,
                "name":       nz["name"],  # Face.name = họ tên đầy đủ của Netizen (identity.md §3)
                "label":      "Face",
                "netizen_id": nz["id"],
            })
            nz["face_id"] = fid
    return faces


def build_facebooks(cfg: Config, netizens: list) -> list:
    facebooks = []
    for nz in netizens:
        if random.random() < cfg.p_facebook:
            fbid  = gen_uuid()
            phone = nz["phones"][0] if nz["phones"] else gen_phone()
            facebooks.append({
                "id":             fbid,
                "name":           gen_vn_name(nz["gender"]),  # title-case, không uppercase
                "entity":         "Facebook",
                "classify":       0,
                "netizen_id":     nz["id"],
                "fb_platform_id": gen_fb_id(),
                "gender":         str(nz["gender"]),
                "phone":          phone,
            })
            nz["facebook_id"] = fbid
    return facebooks


def build_citizens(cfg: Config, netizens: list) -> list:
    citizens = []
    for nz in netizens:
        if random.random() < cfg.p_citizen:
            cid = gen_uuid()
            citizens.append({
                "id":         cid,
                "name":       nz["name"],  # cùng tên + cùng CCCD với Netizen (identity.md §4)
                "entity":     "Citizen",
                "netizen_id": nz["id"],
                "cccd":       nz["cccd"],
                "district":   random.choice(VN_DISTRICTS),
                "commune":    random.choice(VN_COMMUNES),
                "marital":    random.choice(MARITAL_STATUS),
                "ethnicity":  random.choice(ETHNIC_GROUPS),
            })
            nz["citizen_id"] = cid
    return citizens


# ── Family relation helpers ───────────────────────────────────────────────────

def _assign_couples(netizens: list) -> None:
    indices = list(range(len(netizens)))
    random.shuffle(indices)
    for i in range(0, len(indices) - 1, 2):
        a, b = indices[i], indices[i + 1]
        if (random.random() < 0.5
                and netizens[a]["idx_couple"] is None
                and netizens[b]["idx_couple"] is None):
            netizens[a]["idx_couple"] = b
            netizens[b]["idx_couple"] = a


def _assign_parent_child(netizens: list) -> None:
    older   = [i for i, nz in enumerate(netizens) if nz["birth_year"] <= 1975]
    younger = [i for i, nz in enumerate(netizens) if nz["birth_year"] >= 1985]
    males   = [i for i in older if netizens[i]["gender"] == 1]
    females = [i for i in older if netizens[i]["gender"] == 0]

    for y in younger[:min(len(younger), len(older) * 2)]:
        if males and random.random() < 0.45:
            father_idx = random.choice(males)
            netizens[y]["idx_father"] = father_idx
            netizens[father_idx]["idx_children"].append(y)
        if females and random.random() < 0.45:
            mother_idx = random.choice(females)
            if mother_idx != netizens[y]["idx_father"]:
                netizens[y]["idx_mother"] = mother_idx
                netizens[mother_idx]["idx_children"].append(y)


def _assign_coparents(netizens: list) -> None:
    for nz in netizens:
        fi, mi = nz["idx_father"], nz["idx_mother"]
        if fi is not None and mi is not None:
            if mi not in netizens[fi]["idx_coparents"]:
                netizens[fi]["idx_coparents"].append(mi)
            if fi not in netizens[mi]["idx_coparents"]:
                netizens[mi]["idx_coparents"].append(fi)


def _assign_representatives(netizens: list) -> None:
    n = len(netizens)
    for i in range(n):
        if random.random() < 0.05:
            candidates = [j for j in range(n) if j != i]
            if candidates:
                netizens[i]["idx_representative"] = random.choice(candidates)


def _assign_householders(netizens: list) -> None:
    for i, nz in enumerate(netizens):
        if nz["idx_couple"] is not None and random.random() < 0.5:
            nz["idx_householder"] = nz["idx_couple"]
        elif nz["idx_father"] is not None:
            nz["idx_householder"] = nz["idx_father"]
        else:
            nz["idx_householder"] = i


def assign_family_relations(netizens: list) -> None:
    _assign_couples(netizens)
    _assign_parent_child(netizens)
    _assign_coparents(netizens)
    _assign_representatives(netizens)
    _assign_householders(netizens)


def enrich_netizen_family_props(netizens: list) -> None:
    for i, nz in enumerate(netizens):
        props = nz["family_props"]

        if nz["idx_father"] is not None:
            father = netizens[nz["idx_father"]]
            props["father[0].fatherIdentityId_s_srcha"] = father["cccd"]
            props["father[0].fatherNationalId_s_srcha"] = father["cmnd"]

        if nz["idx_mother"] is not None:
            mother = netizens[nz["idx_mother"]]
            props["mother[0].motherIdentityId_s_srcha"] = mother["cccd"]
            props["mother[0].motherNationalId_s_srcha"] = mother["cmnd"]

        if nz["idx_couple"] is not None:
            couple = netizens[nz["idx_couple"]]
            props["couple[0].coupleIdentityId_s_srcha"] = couple["cccd"]
            props["couple[0].coupleNationalId_s_srcha"] = couple["cmnd"]

        hh_idx = nz["idx_householder"]
        if hh_idx is not None and hh_idx != i:
            holder = netizens[hh_idx]
            props["houseHolder[0].houseHolderIdentityId_s_srcha"] = holder["cccd"]
            props["houseHolder[0].houseHolderNationalId_s_srcha"] = holder["cmnd"]

        for k, child_idx in enumerate(nz["idx_children"][:3]):
            props[f"child[{k}].childIdentityID_s_srcha"] = netizens[child_idx]["cccd"]


def build_phone_contacts(phones: list, max_per: int = 5) -> list:
    all_ids = [p["id"] for p in phones]
    if len(all_ids) < 2:
        return []
    contacts = []
    for phone in phones:
        others  = [pid for pid in all_ids if pid != phone["id"]]
        targets = random.sample(others, k=min(random.randint(0, max_per), len(others)))
        for target_id in targets:
            contacts.append({"from_id": phone["id"], "to_id": target_id})
    return contacts


def build_companies(cfg: Config, netizens: list, phones: list) -> list:
    phone_ids   = [p["id"]  for p  in phones]
    netizen_ids = [nz["id"] for nz in netizens]
    companies   = []
    for _ in range(cfg.n_company):
        tax      = gen_tax()
        commune  = random.choice(VN_COMMUNES)
        district = random.choice(VN_DISTRICTS)
        province = random.choice(VN_PROVINCES)
        reg_year = random.randint(1995, 2022)
        cre_year = min(2024, reg_year + random.randint(0, 2))
        capital  = random.randint(1, 100) * 1_000_000_000
        companies.append({
            "id":           gen_uuid(),
            "name":         f"{random.choice(COMPANY_PREFIXES)} {random.choice(COMPANY_SUFFIXES)}",
            "entity":       "Company",
            "classify":     0,
            "tax":          tax,
            "address":      f"{commune},{district},{province}",
            "commune":      commune,
            "district":     district,
            "province":     province,
            "reg_date":     gen_iso_date(reg_year, reg_year),
            "created_date": gen_iso_date(cre_year, cre_year),
            "status":       random.choice(COMPANY_STATUSES),
            "capital":      str(capital),
            "type":         random.choice(COMPANY_TYPES),
            "sector":       random.choice(SECTORS),
            "director":     gen_vn_name(random.choice([0, 1])),
            "accountant":   gen_vn_name(random.choice([0, 1])),
            "phone_ids":    random.sample(phone_ids, k=min(random.randint(0, 2), len(phone_ids))) if phone_ids else [],
            "rep_netizen_id": random.choice(netizen_ids) if netizens else None,
        })
    return companies


def collect_family_rels(netizens: list) -> dict:
    """Gom các cạnh quan hệ gia đình thành dict {rel_name: [{"aid": ..., "bid": ...}]}."""
    result = {rel: [] for rel in [
        "FATHER_OF", "MOTHER_OF", "HAS_COUPLE",
        "HAS_COPARENT", "HAS_HOUSEHOLDER", "HAS_REPRESENTATIVE",
    ]}
    for i, nz in enumerate(netizens):
        nid = nz["id"]
        if nz["idx_father"] is not None:
            result["FATHER_OF"].append({"aid": netizens[nz["idx_father"]]["id"], "bid": nid})
        if nz["idx_mother"] is not None:
            result["MOTHER_OF"].append({"aid": netizens[nz["idx_mother"]]["id"], "bid": nid})
        if nz["idx_couple"] is not None and nz["idx_couple"] > i:
            result["HAS_COUPLE"].append({"aid": nid, "bid": netizens[nz["idx_couple"]]["id"]})
        for cp in nz["idx_coparents"]:
            if cp > i:
                result["HAS_COPARENT"].append({"aid": nid, "bid": netizens[cp]["id"]})
        hh = nz["idx_householder"]
        if hh is not None and hh != i:
            result["HAS_HOUSEHOLDER"].append({"aid": nid, "bid": netizens[hh]["id"]})
        if nz["idx_representative"] is not None:
            result["HAS_REPRESENTATIVE"].append({"aid": nid, "bid": netizens[nz["idx_representative"]]["id"]})
    return result
