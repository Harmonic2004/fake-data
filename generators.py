import random
import uuid
from datetime import datetime, timedelta

from faker import Faker

from constants import (
    SURNAME_NAMES, SURNAME_WEIGHTS,
    MALE_MIDDLE, FEMALE_MIDDLE, MALE_GIVEN, FEMALE_GIVEN,
    PHONE_PREFIXES, PLATE_PROVINCE_CODES, PLATE_SERIES,
    VN_COMMUNES, VN_DISTRICTS, VN_PROVINCES,
)

# Faker chỉ dùng để sinh text ngẫu nhiên — KHÔNG sinh tên người
fake = Faker("vi_VN")
random.seed(42)
Faker.seed(42)


# ── Name generators ───────────────────────────────────────────────────────────

def gen_vn_name(gender: int) -> str:
    """Title-case Vietnamese full name theo giới tính."""
    surname = random.choices(SURNAME_NAMES, weights=SURNAME_WEIGHTS)[0]
    if gender == 1:
        middle = random.choice(MALE_MIDDLE) if random.random() < 0.80 else None
        given  = random.choice(MALE_GIVEN)
    else:
        middle = random.choice(FEMALE_MIDDLE) if random.random() < 0.85 else None
        given  = random.choice(FEMALE_GIVEN)
    parts = [surname] + ([middle] if middle else []) + [given]
    return " ".join(parts)


def gen_vn_name_upper(gender: int) -> str:
    """Uppercase — dùng cho dữ liệu Restricted (Netizen/Citizen)."""
    return gen_vn_name(gender).upper()


def gen_vn_surname() -> str:
    return random.choices(SURNAME_NAMES, weights=SURNAME_WEIGHTS)[0]


def gen_mention_name(full_upper: str) -> str:
    """
    Sinh tên mention từ tên đầy đủ (uppercase) theo phong cách báo chí.
    Trả về title-case; có thể là tên đầy đủ, bỏ họ, hoặc chỉ tên chính.
    """
    parts = full_upper.title().split()
    if len(parts) <= 1:
        return " ".join(parts)
    style = random.choices(
        ["full", "no_surname", "given_only"],
        weights=[0.40,   0.35,         0.25],
    )[0]
    if style == "full":        return " ".join(parts)
    if style == "no_surname":  return " ".join(parts[1:])
    return parts[-1]


# ── ID / số định danh generators ─────────────────────────────────────────────

def gen_uuid() -> str:
    return str(uuid.uuid4())


def gen_cccd(province_code: str, gender: int, birth_year: int) -> str:
    g_century = (0 if gender == 1 else 1) if birth_year < 2000 else (2 if gender == 1 else 3)
    return f"{province_code}{g_century}{str(birth_year)[-2:]}{random.randint(0, 999_999):06d}"


def gen_cmnd()   -> str: return str(random.randint(100_000_000, 999_999_999))
def gen_tax()    -> str: return str(random.randint(1_000_000_000, 9_999_999_999))
def gen_si()     -> str: return str(random.randint(1_000_000_000, 9_999_999_999))
def gen_fb_id()  -> str: return str(random.randint(100_000_000_000_000, 999_999_999_999_999))


def gen_hi(si: str) -> str:
    prefix = random.choice(["DN","GD","HS","HN","HC","BT","LC","QN"])
    return f"{prefix}{random.randint(10, 99)}{si}"


# ── Phương tiện generators ────────────────────────────────────────────────────

def gen_phone()  -> str: return random.choice(PHONE_PREFIXES) + f"{random.randint(0, 9_999_999):07d}"
def gen_plate()  -> str: return f"{random.choice(PLATE_PROVINCE_CODES)}{random.choice(PLATE_SERIES)}{random.randint(10000, 99999)}"
def gen_engine() -> str: return "".join(random.choices("ABCDEFGHKLMNPRSTUVXY", k=5)) + str(random.randint(1_000_000, 9_999_999))
def gen_vin()    -> str: return "".join(random.choices("ABCDEFGHJKLMNPRSTUVWXYZ0123456789", k=17))


# ── Date generators ───────────────────────────────────────────────────────────

def gen_dob_iso(birth_year: int) -> str:
    return f"{birth_year}-{random.randint(1,12):02d}-{random.randint(1,28):02d}T00:00:00.000000000Z"


def dob_display(iso: str) -> str:
    year, month, day = iso.split("T")[0].split("-")
    return f"{day}-{month}-{year}"


def gen_publish_date(y0: int = 2010, y1: int = 2025) -> str:
    total_days = (datetime(y1, 12, 31) - datetime(y0, 1, 1)).days
    date = datetime(y0, 1, 1) + timedelta(days=random.randint(0, total_days))
    return date.strftime(f"%Y-%m-%d {random.randint(0,23):02d}:{random.randint(0,59):02d}:00")


def gen_iso_date(y0: int = 1990, y1: int = 2024) -> str:
    total_days = (datetime(y1, 12, 31) - datetime(y0, 1, 1)).days
    date = datetime(y0, 1, 1) + timedelta(days=random.randint(0, total_days))
    return date.strftime("%Y-%m-%dT00:00:00.000000000Z")


def gen_address() -> str:
    return f"{random.choice(VN_COMMUNES)},{random.choice(VN_DISTRICTS)},{random.choice(VN_PROVINCES)}"
