# ── Vietnamese name tables (identity.md §0) — cấm dùng fake.name() ──────────

SURNAMES = [
    ("Nguyễn", 38.0), ("Trần", 11.0), ("Lê", 9.5),  ("Phạm", 7.1),
    ("Hoàng",  2.6),  ("Huỳnh", 2.6), ("Phan", 4.5), ("Vũ",  2.0), ("Võ",    1.9),
    ("Đặng",   2.1),  ("Bùi",  2.0),  ("Đỗ",  1.4),  ("Hồ",  1.3), ("Ngô",   1.3),
    ("Dương",  1.0),  ("Lý",   0.5),  ("Đào", 0.4),  ("Đoàn",0.4), ("Trịnh", 0.4),
    ("Mai",    0.3),  ("Cao",  0.3),  ("Lưu", 0.3),  ("Hà",  0.3), ("Tạ",    0.2),
    ("Châu",   0.2),  ("Vương",0.2),  ("Trương",0.5), ("Đinh",0.4),
]
SURNAME_NAMES   = [name   for name,   _ in SURNAMES]
SURNAME_WEIGHTS = [weight for _, weight in SURNAMES]

MALE_MIDDLE   = ["Văn","Hữu","Đức","Quốc","Minh","Công","Xuân","Đình",
                 "Thành","Bá","Tiến","Mạnh","Ngọc","Trọng","Thế","Gia",
                 "Hoàng","Phú","Duy","Khắc","Đăng","Anh","Quang","Tuấn"]
FEMALE_MIDDLE = ["Thị","Ngọc","Thanh","Thu","Thúy","Hồng","Kim",
                 "Phương","Mỹ","Diệu","Như","Bích","Khánh","Quỳnh",
                 "Hương","Lan","Hoài","Bảo","Yến","Thùy"]
MALE_GIVEN    = ["An","Anh","Bình","Cường","Dũng","Đạt","Đức","Hải",
                 "Hiếu","Hoàng","Hùng","Huy","Khánh","Kiên","Long",
                 "Minh","Nam","Nghĩa","Phong","Phúc","Quân","Quang",
                 "Sơn","Tâm","Tân","Thắng","Thành","Tiến","Toàn","Trung",
                 "Tú","Tuấn","Vinh","Vũ","Khoa","Bảo","Đăng","Khang",
                 "Lâm","Nhân","Hậu","Kiệt","Lộc","Phát","Thiện","Việt"]
FEMALE_GIVEN  = ["An","Anh","Châu","Chi","Dung","Duyên","Giang","Hà",
                 "Hạnh","Hiền","Hoa","Hồng","Hương","Huyền","Lan",
                 "Linh","Loan","Ly","Mai","My","Nga","Ngân","Ngọc",
                 "Nhung","Oanh","Phương","Quỳnh","Thảo","Thu","Thủy",
                 "Trang","Trinh","Tuyết","Uyên","Vân","Vy","Yến","Ánh",
                 "Diệp","Hằng","Khánh","Nhi","Trâm","Thư","Hân"]

# ── Địa danh & mã hành chính ──────────────────────────────────────────────────

VN_PROVINCE_CODES = [
    "001","002","004","006","008","010","011","012","014","015",
    "017","018","019","020","022","024","025","026","027","030",
    "031","033","034","035","036","037","038","040","042","044",
    "045","046","048","049","051","052","054","056","058","060",
    "062","064","066","067","068","070","072","074","075","077",
    "079","080","082","083","084","086","087","089","091","092",
    "093","094","095","096",
]
PLATE_PROVINCE_CODES = [
    "11","12","14","15","17","18","19","20","21","22","23","24",
    "25","26","27","28","29","30","31","32","33","34","35","36",
    "37","38","39","40","41","43","47","48","49","51","52","53",
    "54","55","56","57","58","59","60","61","62","63","64","65",
    "66","67","68","69","70","71","72","73","74","75","76","77",
    "78","79","81","82","83","84","85","86","92","93","95","97","98","99",
]
PLATE_SERIES   = list("ABCDEFGHKLMNPRSTUVXY")
PHONE_PREFIXES = [
    "032","033","034","035","036","037","038","039",
    "070","076","077","078","079","081","082","083","084","085",
    "086","088","089","090","091","092","093","094",
    "096","097","098","099","052","056","058","059",
]
VN_DISTRICTS = ["Quận 1","Quận 3","Quận 7","Quận Bình Thạnh","Huyện Củ Chi",
                "Quận Hoàn Kiếm","Quận Ba Đình","Quận Đống Đa","Huyện Đông Anh",
                "Huyện Quế Võ","Thành phố Biên Hòa","Thành phố Nha Trang",
                "Huyện Bắc Quang","Thành phố Tân An","Quận Hải Châu"]
VN_COMMUNES  = ["Phường 1","Phường 2","Phường 3","Phường Bến Nghé",
                "Xã Mỹ Hoà","Xã Phú Hữu","Thị trấn Việt Quang",
                "Xã An Ninh","Phường Tân Phú","Xã Đông Lợi","Phường Láng Hạ"]
VN_PROVINCES = ["Hà Nội","Thành phố Hồ Chí Minh","Đà Nẵng","Hải Phòng","Cần Thơ",
                "Hà Giang","Lạng Sơn","Quảng Ninh","Bắc Giang","Phú Thọ",
                "Thái Nguyên","Yên Bái","Lào Cai","Điện Biên","Sơn La",
                "Ninh Bình","Thanh Hóa","Nghệ An","Hà Tĩnh","Quảng Bình",
                "Thừa Thiên Huế","Quảng Nam","Bình Định","Khánh Hòa",
                "Đắk Lắk","Lâm Đồng","Bình Phước","Bình Dương","Đồng Nai",
                "Bà Rịa - Vũng Tàu","Long An","Tiền Giang","Vĩnh Long",
                "An Giang","Kiên Giang","Sóc Trăng","Cà Mau"]

# ── Phương tiện & cá nhân ─────────────────────────────────────────────────────

ETHNIC_GROUPS  = ["Kinh","Tày","Thái","Mường","Khmer","Mông","Nùng","Hoa","Dao",
                  "Gia Rai","Ê Đê","Ba Na","Sán Chay","Chăm","Cơ Ho","Xơ Đăng",
                  "Sán Dìu","Hrê","Ra Glai","Mnông","Xtiêng","Bru Vân Kiều","Thổ",
                  "Giáy","Cơ Tu","Gié Triêng","Mạ","Khơ mú","La Chí","Cống"]
MARITAL_STATUS = ["Chưa có vợ/chồng","Đang có vợ/chồng","Ly hôn","Ly thân","Goá"]
VEHICLE_TYPES  = ["Hai bánh từ 50-175cm3","Ô tô con (dưới 9 chỗ)","Ô tô tải","Xe máy điện"]
CAR_BRANDS     = ["HONDA","YAMAHA","SUZUKI","PIAGGIO","SYM","TOYOTA","FORD",
                  "HYUNDAI","KIA","MAZDA","VINFAST","MITSUBISHI","NISSAN","ANGEL"]
COLORS         = ["Đen","Trắng","Đỏ","Xanh dương","Xanh lá","Bạc","Vàng","Xám","Nâu","Đen Đỏ"]

# ── Doanh nghiệp ─────────────────────────────────────────────────────────────

COMPANY_PREFIXES = ["CÔNG TY TNHH","CÔNG TY CỔ PHẦN","DOANH NGHIỆP TƯ NHÂN"]
COMPANY_SUFFIXES = ["VĨNH HÀ","TRƯỜNG THỊNH","PHÚ QUANG","MINH ANH","ĐẠI PHÁT",
                    "THÀNH CÔNG","BÌNH AN","HOÀNG GIA","VIỆT PHÁT","TÂN TIẾN"]
COMPANY_TYPES    = ["TNHH từ 2 TV trở lên","TNHH 1 TV","Cổ phần","Hợp danh","Tư nhân"]
COMPANY_STATUSES = ["Đang hoạt động","Ngừng Hoạt Động","Tạm ngừng kinh doanh"]
SECTORS          = ["Xây dựng công trình kỹ thuật dân dụng",
                    "Vận tải hàng hóa bằng đường bộ","Bán buôn thực phẩm",
                    "Sản xuất phần mềm máy tính","Dịch vụ tư vấn quản lý",
                    "Bán lẻ hàng tiêu dùng","Giáo dục và đào tạo",
                    "Y tế và dược phẩm","Tài chính và ngân hàng"]

# ── Tin tức / sự kiện ─────────────────────────────────────────────────────────

NEWS_ACTIONS   = ["phát biểu tại","tham dự","chủ trì","ký kết hợp đồng với",
                  "khai trương","thành lập","bị bắt giữ tại","được bổ nhiệm vào",
                  "phê duyệt dự án","làm việc với","tuyên bố về","trao giải thưởng",
                  "ghi bàn phút","phản lưới phút","được bầu làm","từ chức khỏi"]
NEWS_EVENTS    = ["Hội nghị thường niên","Cuộc họp khẩn cấp","Lễ khai mạc",
                  "Phiên tòa xét xử","Lễ ký kết hợp tác","Hội thảo quốc tế",
                  "Diễn đàn kinh tế","Bầu cử Quốc hội","Giải thể thao quốc gia",
                  "Triển lãm công nghệ","Hội nghị cấp cao ASEAN","Lễ khởi công dự án",
                  "Đại hội toàn quốc","Phiên họp Chính phủ","Đại hội Đảng"]
NEWS_LOCATIONS = ["Hà Nội","TP Hồ Chí Minh","Đà Nẵng","Cần Thơ","Hải Phòng",
                  "Hà Giang","Quảng Ninh","Nghệ An","Thanh Hóa","Bình Dương",
                  "Khánh Hòa","Lâm Đồng","Gia Lai","Bình Thuận"]
MINISTRY_AREAS = ["Quốc phòng","Tài chính","Giáo dục","Y tế","Công an",
                  "Tư pháp","Ngoại giao","Nội vụ","Công thương","Khoa học và Công nghệ"]
