from dataclasses import dataclass


@dataclass
class Config:
    n_netizen:               int   = 2000
    n_person:                int   = 1500
    n_organization:          int   = 400
    n_event:                 int   = 600
    n_document:              int   = 800
    n_company:               int   = 200
    vehicle_per_netizen_min: int   = 0
    vehicle_per_netizen_max: int   = 3
    phone_per_netizen_min:   int   = 1
    phone_per_netizen_max:   int   = 2
    p_face:                  float = 0.6
    p_facebook:              float = 0.4
    p_citizen:               float = 0.8
    neo4j_uri:               str   = "bolt://localhost:7687"
    neo4j_user:              str   = "neo4j"
    neo4j_pass:              str   = "password123"
    es_host:                 str   = "http://localhost:9200"


SMALL_CONFIG = Config(
    n_netizen=50, n_person=40, n_organization=15,
    n_event=20,   n_document=25, n_company=10,
)
