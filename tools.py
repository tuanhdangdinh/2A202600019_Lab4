from langchain_core.tools import tool

# ============================================================
# MOCK DATA — Dữ liệu giả lập hệ thống du lịch
# Lưu ý: Giá cả có logic (VD: cuối tuần đắt hơn, hạng cao hơn đắt hơn)
# Sinh viên cần đọc hiểu data để debug test cases.
# ============================================================

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air",      "departure": "08:30", "arrival": "09:50", "price":   890_000, "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "07:30", "arrival": "09:40", "price":   950_000, "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "13:00", "arrival": "14:20", "price":   780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "15:00", "arrival": "16:00", "price":   650_000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury",  "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê",    "rating": 4.5},
        {"name": "Sala Danang Beach",   "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê",    "rating": 4.3},
        {"name": "Fivitel Danang",      "stars": 3, "price_per_night":   650_000, "area": "Sơn Trà",   "rating": 4.1},
        {"name": "Memory Hostel",       "stars": 2, "price_per_night":   250_000, "area": "Hải Châu",  "rating": 4.6},
        {"name": "Christina's Homestay","stars": 2, "price_per_night":   350_000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort",     "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài",    "rating": 4.4},
        {"name": "Sol by Meliá",        "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort",       "stars": 3, "price_per_night":   800_000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel",     "stars": 2, "price_per_night":   200_000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel",           "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central",     "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel",    "stars": 3, "price_per_night":   550_000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room",     "stars": 2, "price_per_night":   180_000, "area": "Quận 1", "rating": 4.6},
    ],
}


def _format_price(amount: int) -> str:
    """Helper: Định dạng số tiền có dấu chấm phân cách. VD: 1450000 -> 1.450.000đ"""
    return f"{amount:,}đ".replace(",", ".")


@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.
    Tham số:
    - origin: thành phố khởi hành (VD: 'Hà Nội', 'Hồ Chí Minh')
    - destination: thành phố đến (VD: 'Đà Nẵng', 'Phú Quốc')
    Trả về danh sách chuyến bay với hãng, giờ bay, giá vé.
    Nếu không tìm thấy tuyến bay, trả về thông báo không có chuyến.
    """
    try:
        # Chuẩn hóa tên thành phố: strip khoảng trắng thừa
        origin = origin.strip()
        destination = destination.strip()

        key = (origin, destination)
        reverse_key = (destination, origin)

        # Tìm theo chiều xuôi
        flights = FLIGHTS_DB.get(key)

        # Nếu không có, thử chiều ngược
        if flights is None:
            flights = FLIGHTS_DB.get(reverse_key)
            if flights is not None:
                # Đổi chiều: thực ra là tuyến ngược, thông báo rõ
                note = f"⚠️ Không tìm thấy tuyến {origin} → {destination}, nhưng có tuyến ngược chiều {destination} → {origin}:\n\n"
                origin, destination = destination, origin
            else:
                return (
                    f"❌ Không tìm thấy chuyến bay từ {origin} đến {destination}.\n"
                )
        else:
            note = ""

        # Sắp xếp theo giá tăng dần để dễ so sánh
        flights_sorted = sorted(flights, key=lambda f: f["price"])

        lines = [f"{note}✈️ Danh sách chuyến bay từ {origin} → {destination}:\n"]
        for i, f in enumerate(flights_sorted, start=1):
            class_label = "Thương gia" if f["class"] == "business" else "Phổ thông"
            lines.append(
                f"  {i}. {f['airline']}\n"
                f"     🕐 {f['departure']} → {f['arrival']}\n"
                f"     💺 Hạng: {class_label}\n"
                f"     💰 Giá: {_format_price(f['price'])}\n"
            )

        cheapest = flights_sorted[0]
        lines.append(
            f"💡 Rẻ nhất: {cheapest['airline']} lúc {cheapest['departure']} — {_format_price(cheapest['price'])}"
        )

        return "\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi khi tìm kiếm chuyến bay: {str(e)}. Vui lòng thử lại."


@tool
def search_hotels(city: str, max_price_per_night: int = 99_999_999) -> str:
    """
    Tìm kiếm khách sạn tại một thành phố, có thể lọc theo giá tối đa mỗi đêm.
    Tham số:
    - city: tên thành phố (VD: 'Đà Nẵng', 'Phú Quốc', 'Hồ Chí Minh')
    - max_price_per_night: giá tối đa mỗi đêm (VNĐ), mặc định không giới hạn
    Trả về danh sách khách sạn phù hợp với tên, số sao, giá, khu vực, rating.
    """
    try:
        city = city.strip()

        all_hotels = HOTELS_DB.get(city)
        if all_hotels is None:
            return (
                f"❌ Không tìm thấy dữ liệu khách sạn tại {city}.\n"
            )

        # Lọc theo giá tối đa
        filtered = [h for h in all_hotels if h["price_per_night"] <= max_price_per_night]

        if not filtered:
            min_available = min(h["price_per_night"] for h in all_hotels)
            return (
                f"❌ Không tìm thấy khách sạn tại {city} với giá dưới "
                f"{_format_price(max_price_per_night)}/đêm.\n"
                f"💡 Khách sạn rẻ nhất hiện có: {_format_price(min_available)}/đêm. "
                "Hãy thử tăng ngân sách hoặc đổi thành phố."
            )

        # Sắp xếp theo rating giảm dần
        filtered_sorted = sorted(filtered, key=lambda h: h["rating"], reverse=True)

        price_note = f" (dưới {_format_price(max_price_per_night)}/đêm)" if max_price_per_night < 99_999_999 else ""
        lines = [f"🏨 Khách sạn tại {city}{price_note}, xếp theo đánh giá:\n"]

        for i, h in enumerate(filtered_sorted, start=1):
            stars = "⭐" * h["stars"]
            lines.append(
                f"  {i}. {h['name']} {stars}\n"
                f"     📍 Khu vực: {h['area']}\n"
                f"     💰 Giá: {_format_price(h['price_per_night'])}/đêm\n"
                f"     ⭐ Rating: {h['rating']}/5\n"
            )

        best = filtered_sorted[0]
        lines.append(
            f"💡 Đánh giá cao nhất: {best['name']} ({best['rating']}/5) — {_format_price(best['price_per_night'])}/đêm"
        )

        return "\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi khi tìm kiếm khách sạn: {str(e)}. Vui lòng thử lại."


@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại sau khi trừ các khoản chi phí.
    Tham số:
    - total_budget: tổng ngân sách ban đầu (VNĐ)
    - expenses: chuỗi mô tả các khoản chi, mỗi khoản cách nhau bởi dấu phẩy,
      định dạng 'tên_khoản:số_tiền' (VD: 'vé_máy_bay:890000,khách_sạn:650000')
    Trả về bảng chi tiết các khoản chi và số tiền còn lại.
    Nếu vượt ngân sách, cảnh báo rõ ràng số tiền thiếu.
    """
    try:
        # Parse chuỗi expenses thành dict {tên: số_tiền}
        expense_dict: dict[str, int] = {}

        if not expenses.strip():
            return "❌ Danh sách chi phí trống. Vui lòng nhập ít nhất một khoản chi."

        items = expenses.split(",")
        for item in items:
            item = item.strip()
            if not item:
                continue

            if ":" not in item:
                return (
                    f"❌ Định dạng sai tại khoản '{item}'.\n"
                    "Đúng định dạng: 'tên_khoản:số_tiền' (VD: 'vé_máy_bay:890000,khách_sạn:650000')"
                )

            parts = item.split(":", 1)
            name = parts[0].strip().replace("_", " ").title()
            try:
                amount = int(float(parts[1].strip()))
                if amount < 0:
                    return f"❌ Số tiền không được âm tại khoản '{name}'."
            except ValueError:
                return (
                    f"❌ Giá trị không hợp lệ tại khoản '{name}': '{parts[1].strip()}'.\n"
                    "Vui lòng nhập số nguyên (VD: 890000)."
                )

            expense_dict[name] = amount

        if not expense_dict:
            return "❌ Không parse được khoản chi nào. Kiểm tra lại định dạng."

        # Tính tổng chi
        total_expense = sum(expense_dict.values())
        remaining = total_budget - total_expense

        # Xây dựng bảng chi tiết
        lines = ["💰 Bảng chi phí chi tiết:\n", "─" * 35]
        for name, amount in expense_dict.items():
            lines.append(f"  • {name}: {_format_price(amount)}")

        lines.append("─" * 35)
        lines.append(f"  📊 Tổng chi:      {_format_price(total_expense)}")
        lines.append(f"  💼 Ngân sách:     {_format_price(total_budget)}")
        lines.append("─" * 35)

        if remaining >= 0:
            lines.append(f"  ✅ Còn lại:       {_format_price(remaining)}")
            # Gợi ý sử dụng số tiền còn lại
            if remaining > 500_000:
                lines.append(
                    f"\n💡 Bạn còn {_format_price(remaining)} để chi cho ăn uống, tham quan và mua sắm!"
                )
            elif remaining > 0:
                lines.append(f"\n⚠️ Còn lại {_format_price(remaining)} — khá ít, hãy chi tiêu cẩn thận!")
            else:
                lines.append("\n✅ Vừa khít ngân sách — hoàn hảo!")
        else:
            overspent = abs(remaining)
            lines.append(f"  ❌ Thiếu:         {_format_price(overspent)}")
            lines.append(
                f"\n🚨 VƯỢT NGÂN SÁCH {_format_price(overspent)}!\n"
                "Gợi ý điều chỉnh:\n"
                "  • Chọn hãng bay rẻ hơn\n"
                "  • Chọn khách sạn ít sao hơn\n"
                "  • Giảm số đêm lưu trú"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi khi tính ngân sách: {str(e)}. Vui lòng kiểm tra lại định dạng đầu vào."
