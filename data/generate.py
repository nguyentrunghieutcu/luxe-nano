"""Makes labelled Luxe commands from templates. Every label is known by construction, so nothing is hand-tagged.

Spans: T new task title, W date/time words, K words naming an existing task, C note/mantra/quote text,
S checklist step, B "how long before" of a reminder, D focus length.
Usage: python data/generate.py OUT.jsonl COUNT SEED
"""
import json, random, re, sys, unicodedata

VERB_OBJ = {
    "gọi điện cho|gọi cho|gọi lại cho|nhắn tin cho|nhắn|hẹn gặp|gặp|trả lời|cảm ơn|chúc mừng sinh nhật|hỏi": "WHO",
    "gửi|viết|soạn|làm|chuẩn bị|hoàn thiện|chỉnh sửa|sửa|duyệt|in|kiểm tra|rà soát|cập nhật|trình|nộp|tổng hợp|xem lại|chốt": "DOC",
    "mua|đặt mua|order|lấy|đổi|trả|ship|bán": "THING",
    "đóng|thanh toán|trả|nộp|chuyển khoản": "BILL",
    "họp|họp với|họp bàn|trao đổi|trao đổi với|call với|meeting với": "TEAM",
    "sửa|fix|test|deploy|review|debug|refactor|code|build|merge|nâng cấp|tối ưu": "TECH",
    "dọn|lau|rửa|sửa|sắp xếp|giặt|thay|bảo dưỡng": "HOME",
    "đi|đi tập|tập|chơi|học|luyện|xem|đọc": "LIFE",
    "đặt|book|huỷ|xác nhận|gia hạn|đăng ký|làm": "BOOK",
    "đăng|quay|dựng|edit|thiết kế|làm|lên ý tưởng|viết kịch bản": "MEDIA",
}
OBJ = {
    "WHO": "mẹ|ba|bố|vợ|chồng|anh Tuấn|chị Hương|anh Nam|em Linh|cô giáo của con|bác sĩ|khách|khách hàng|sếp|kế toán|nhà cung cấp|chị Mai bên ngân hàng|đối tác Nhật|thầy Hùng|ông bà|Thảo|Quân|shop|bên vận chuyển|chủ nhà|luật sư|team marketing|bạn cũ|HR|anh thợ điện",
    "DOC": "báo cáo|báo cáo tháng|báo cáo doanh thu quý 3|hợp đồng|hợp đồng với Vinamilk|báo giá|slide|slide thuyết trình|kế hoạch|kế hoạch năm sau|đề xuất|biên bản họp|hồ sơ thầu|hồ sơ xin visa|CV|email cho khách|bài viết blog|bảng lương|hoá đơn|tài liệu hướng dẫn|danh sách khách mời|bản dịch|file excel|số liệu|đơn xin nghỉ|luận văn chương 2|bài tập toán|proposal|checklist",
    "THING": "sữa|bỉm|rau|trứng và bánh mì|gạo|quà sinh nhật|hoa|áo khoác|giày|thuốc|thuốc cảm|sạc điện thoại|chuột không dây|cà phê|đồ ăn tối|bánh kem|pin|mực in|sách|vé số|nước mắm|quà Tết|đồ chơi cho bé|văn phòng phẩm|cây cảnh",
    "BILL": "tiền điện|tiền nước|tiền nhà|tiền mạng|học phí|học phí cho con|bảo hiểm|thuế|thuế thu nhập cá nhân|thẻ tín dụng|tiền server|tiền góp xe|phí chung cư|phạt nguội|lương nhân viên|tiền hosting",
    "TEAM": "team|team thiết kế|khách hàng|ban giám đốc|đối tác|phòng kinh doanh|nhà đầu tư|phụ huynh|nhóm dự án|bên agency|kế hoạch tuần|ngân sách|về lộ trình sản phẩm|1-1 với Hà|kick off dự án",
    "TECH": "bug thanh toán|bug login|trang chủ|landing page|api|api đơn hàng|app|app ios|server|database|form đăng ký|giao diện mobile|extension|tính năng tìm kiếm|pull request|bản build mới|email template|dark mode|widget thời tiết|CI|trang admin",
    "HOME": "nhà|bếp|phòng ngủ|tủ lạnh|tủ quần áo|xe|xe máy|máy lạnh|máy giặt|bồn nước|sân thượng|bóng đèn|ống nước|bàn làm việc|ban công|rèm",
    "LIFE": "gym|yoga|chạy bộ|bơi|đá bóng|cầu lông|tiếng Anh|tiếng Nhật|IELTS|guitar|sách|10 trang sách|phim|siêu âm|khám răng|khám mắt|cắt tóc|chợ|siêu thị|đám cưới bạn|cà phê với Vy|thiền 10 phút|bài mới|đón con|tiêm vaccine|Đà Lạt|làm căn cước",
    "BOOK": "vé máy bay|vé tàu về quê|khách sạn|bàn nhà hàng|phòng họp|lịch khám|sân bóng|khoá học|bằng lái|hộ chiếu|visa|tên miền|gói bảo hiểm|thẻ gym|xe|lịch phỏng vấn|gia sư|spa",
    "MEDIA": "video|video tiktok|video giới thiệu|reel|bài facebook|bài đăng fanpage|poster|banner|banner Black Friday|logo|thumbnail|podcast|bộ ảnh|menu|brochure|story|newsletter|quảng cáo",
}
TAIL = "||||| cho khách| cho sếp| cho team| cho con| ở quận 7| ở công ty| ở Hà Nội| với chị Hoa| của dự án Luxe| bản cuối| lần 2| trước Tết| tại văn phòng| qua zalo| và gửi lại| cho dự án mới| để kịp tiến độ| bên A| phần 2| 2 chai| 3 cái| về giá"
EN_T = "call mom|call the bank|email the client|send the invoice|buy groceries|buy a birthday gift|book a flight to Tokyo|book a table for two|review the pull request|review the contract|fix the login bug|fix the checkout page|write the blog post|write release notes|prepare the slides|prepare for the interview|pay rent|pay the electricity bill|renew the domain|submit the report|submit my timesheet|update the roadmap|clean the kitchen|walk the dog|pick up the kids|pick up dry cleaning|go to the gym|read a chapter|study Japanese|meet Sarah for coffee|schedule a dentist appointment|order new business cards|plan the team offsite|deploy the new build|test the mobile app|record a demo video|design the banner|backup the database|cancel the subscription|finish the budget|reply to John|water the plants|do laundry|file my taxes|draft the proposal|launch the campaign"
EN_K = "the report|report|landing page|the invoice|client call|the slides|login bug|gym|dentist|the budget|blog post|interview|newsletter|the contract|homepage redesign|weekly review|the presentation|tax filing|team meeting|onboarding docs|the video|app store release"

HOURS = [str(h) for h in range(1, 13)]
DAY = "mai|ngày mai|hôm nay|ngày kia|ngày mốt|thứ 2|thứ hai|thứ 3|thứ ba|thứ tư|thứ 4|thứ năm|thứ 5|thứ sáu|thứ 6|thứ bảy|thứ 7|chủ nhật|cuối tuần|tuần sau|thứ 2 tuần sau|thứ sáu tuần này|chủ nhật tuần này|cuối tháng|đầu tuần sau|tuần tới|tháng sau|thứ bảy này|thứ 6 này|chủ nhật này|tối nay|chiều nay|sáng mai|chiều mai|tối mai|trưa mai|trưa nay|sáng thứ hai|chiều thứ sáu|tối thứ bảy|đầu tháng sau|cn"
EN_DAY = "today|tomorrow|tonight|on Monday|Tuesday|on Wednesday|Thursday|by Friday|Friday|on Saturday|Sunday|next week|next Monday|this weekend|tomorrow morning|tomorrow afternoon|this afternoon|by end of day|next month|on Dec 28|in 2 hours|in 30 minutes|the day after tomorrow"

R = random.Random()
pick = lambda s: R.choice(s.split("|") if isinstance(s, str) else s)
chance = lambda p: R.random() < p


def clock_vi():
    h = R.randint(1, 23)
    return pick([f"{h}h", f"{h}h", f"{h} giờ", f"{h}h{pick('15|30|45|05|20')}", f"{h}:{pick('00|15|30|45')}", f"{h} giờ {pick('15|30|45')}", f"{h}g", f"{h}h rưỡi", f"{pick('8|9|10|7')} rưỡi", f"{R.randint(1,11)}h {pick('sáng|chiều|tối|trưa')}", f"{R.randint(1,11)} giờ {pick('sáng|chiều|tối')}"])


def date_num():
    d, m = R.randint(1, 28), R.randint(1, 12)
    return pick([f"{d}/{m}", f"{d}/{m}", f"ngày {d}/{m}", f"{d}-{m}", f"{d}/{m}/2027", f"ngày {d} tháng {m}", f"ngày {d}", f"mùng {R.randint(1,10)}"])


def when_vi():
    day = date_num() if chance(0.2) else pick(DAY)
    lead = pick("||||lúc |vào |vào lúc |trước |khoảng ")
    k = R.random()
    if k < 0.36: s = day
    elif k < 0.55: s = f"{clock_vi()} {day}"
    elif k < 0.74: s = f"{day} {pick('||lúc |vào lúc |khoảng ')}{clock_vi()}"
    elif k < 0.9: s = clock_vi()
    elif k < 0.95: s = pick(["sau", "trong", "trong vòng"]) + f" {R.randint(1,50)} {pick('phút|tiếng|giờ|ngày|p')}" + pick("|| nữa| tới"); lead = ""
    else: s = f"{R.randint(1,50)} {pick('phút|tiếng')} nữa"; lead = ""
    return (lead + s).strip()


def when_en():
    h = R.randint(1, 12)
    clock = pick([f"{h}pm", f"{h}am", f"{h}:30 pm", f"{h}:{pick('00|15|45')}", f"{h} pm", "noon"])
    k = R.random()
    if k < 0.45: return pick(EN_DAY)
    if k < 0.8: return f"{pick(EN_DAY)} {pick('at |at ||')}{clock}"
    return pick("at |by |at ") + clock


# Ordinary words strung together: the content means nothing, so the model has to find a title by its place in the sentence.
LEX = [w for w in open("data/words.txt", encoding="utf-8").read().split() if re.search("[à-ỹđ]", w) and len(w) > 1]
LEX_EN = "alpha budget camera deck export filter garden header invoice jacket kernel ledger market notebook orbit panel quarter router schema ticket upload vendor window yearly zone plan draft mockup sprint launch asset metric".split()
STOP = set("mai nay kia mốt sáng trưa chiều tối giờ phút tiếng ngày tuần tháng năm thứ sau trước nhật mỗi hàng hằng nhắc gấp và rồi với xong đã nhé nhớ việc lúc vào hôm khoảng cao thấp".split())


def wordy(a, b):
    out = []
    while len(out) < R.randint(a, b):
        w = pick(LEX)
        if w not in STOP: out.append(w)
    return " ".join(out)


def title_vi():
    if chance(0.12): return f"{pick(pick(list(VERB_OBJ)))} {wordy(1, 4)}"
    if chance(0.04): return f"{pick('fix|check|update|review|test|setup|call|book|design|họp|sync|demo|ship')} {pick(LEX_EN)}" + pick(f"|| {pick(LEX_EN)}| cho {pick(OBJ['WHO'])}")
    if chance(0.05): return pick("fix bug|deploy|viết changelog|test|họp|gym|chạy bộ|nấu cơm|đi chợ|giặt đồ|dọn nhà|đón con|ăn sáng|học bài|làm bài tập|ngủ sớm|uống nước|uống vitamin|đọc sách|backup|đổ xăng|rửa xe|thay nhớt|đổi mật khẩu|đi bộ|tưới cây|cho mèo ăn|tắm cho chó|đổ rác|ký giấy|lấy máu xét nghiệm|review code|báo cáo thuế")
    if chance(0.06): return pick("về quê|bay vào Sài Gòn|sinh nhật mẹ|giỗ ông nội|deadline đồ án|phỏng vấn|khai giảng của con|tái khám|team building|đi làm|hiến máu|chuyển nhà|bảo vệ luận án|ăn trưa với sếp|dự hội thảo AI|trực đêm|nghỉ phép|livestream bán hàng|training nhân viên mới|onsite khách")
    verbs, kind = R.choice(list(VERB_OBJ.items()))
    s = f"{pick(verbs)} {pick(OBJ[kind])}"
    if chance(0.35): s += pick(TAIL)
    if chance(0.05): s += " " + pick("ABC Corp|Shopee|FPT|VNPay|Highlands|phòng 302|v2.1|Q4|Figma|Notion")
    if chance(0.08): s = s[0].upper() + s[1:]
    return s


def ref_vi():
    """How people point at an existing task: often just its object."""
    if chance(0.45): return title_vi()
    kind = pick(list(OBJ))
    s = pick(OBJ[kind])
    if kind in ("LIFE", "TEAM") and chance(0.5): s = pick("họp |lịch |buổi |") + s
    if chance(0.12): s += pick(TAIL)
    return s


STEPS = "đặt vé|đặt khách sạn|lên danh sách|liên hệ khách|viết nháp|xin duyệt|chỉnh sửa|đăng bài|mua đồ|test|deploy|khảo sát giá|chọn mẫu|in ấn|gửi mail|họp team|lên kịch bản|quay|dựng|thiết kế|viết code|thuê xe|xếp đồ|chốt ngân sách|kiểm tra lại|gọi xác nhận|thu thập số liệu|làm slide|tập thuyết trình"
EN_STEPS = "draft|review|publish|design|test|write copy|get approval|book a room|send invites|collect data|make slides|deploy|buy supplies"
def note_vi():
    k = R.random()
    if k < 0.3: return pick(NOTES)
    if k < 0.45: return title_vi() + pick("| là 200k| rất ổn| ở tầng 3| cần 2 người| lúc 9h")
    if k < 0.65: return f"{wordy(1, 4)} {R.randint(1, 999)}{pick('g|ml|k|kg| cái| triệu|%|m2|')} {pick([wordy(1, 3), f'{R.randint(1, 60)}{pick(chr(103) + chr(124) + chr(109))} {wordy(1, 2)}', f'{R.randint(1,90)} giây', ''])}".strip()
    if k < 0.8: return f"{pick('số|mã|biển số|size|địa chỉ|link|email|giá|pass|sđt|lịch')} {wordy(1, 3)} {pick(['là', ':', ''])} {R.randint(10, 99999999)}".replace("  ", " ")
    return wordy(3, 9) + (", " + wordy(2, 5) if chance(0.3) else "")


def quote_vi():
    body = pick(QUOTES) if chance(0.35) else (wordy(4, 10) if chance(0.6) else pick(MANTRAS) + ", " + pick(MANTRAS).lower())
    return body + (f" {pick('-|—|–')} {pick('Khổng Tử|Steve Jobs|Albert Einstein|Hồ Chí Minh|Lão Tử|Nam Cao|Mark Twain|Marcus Aurelius|Rumi|khuyết danh')}" if " - " not in body and "—" not in body and chance(0.45) else "")


NOTES = "mật khẩu wifi là luxe2026|số tài khoản 0123456789|khách muốn đổi màu logo|ý tưởng app học từ vựng|size giày 42|mã giảm giá TET50|anh Nam thích uống trà|biển số xe 59A1 12345|công thức bánh flan|link tài liệu ở trên drive|phòng họp tầng 5|chị Mai sinh ngày 12/3|cần thêm nút đăng xuất|giá thuê 8 triệu một tháng|đường tới nhà cô Tư|nên thử quán phở góc phố|sách hay: Nhà giả kim|cuộc họp chốt ngân sách 200 triệu|nhớ tắt máy lạnh khi về|số bảo hành 1900 1234|mã khoá cửa 4821|ý tưởng quà cho vợ|khách chê font chữ nhỏ|quy trình hoàn tiền 7 ngày"
EN_NOTES = "the wifi password is luxe2026|client prefers blue|meeting room is on floor 5|idea for a habit tracker|gift ideas for dad|the door code is 4821|try the new ramen place|budget is 5k|Anna likes tea|use a bigger font"
MANTRAS = "Tôi đủ tốt|Từng bước một|Bình tĩnh và tiếp tục|Hôm nay là một ngày mới|Làm ít nhưng làm tới|Không vội, không ngừng|Biết ơn mỗi ngày|Kỷ luật là tự do|Tập trung vào điều quan trọng|Mọi việc rồi sẽ ổn|Thở sâu và bắt đầu|Hoàn thành hơn hoàn hảo|Slow is smooth|Progress over perfection|I can do hard things|One thing at a time|Keep it simple"
QUOTES = "Có công mài sắt có ngày nên kim|Học, học nữa, học mãi - Lenin|Thất bại là mẹ thành công|Không có áp lực, không có kim cương - Thomas Carlyle|Cuộc sống là những chuyến đi|The best way out is always through — Robert Frost|Simplicity is the ultimate sophistication - Leonardo da Vinci|Done is better than perfect|Nơi nào có ý chí nơi đó có con đường|Hãy là chính mình - Oscar Wilde"

ME = "|||mình |tôi |em |anh |giúp mình |giùm mình |giúp em |hộ mình |cho mình |cho tôi |dùm |giúp tôi "
POLITE = "||||||| nhé| nha| giúp mình| giùm| đi| với| nhé bạn| nhen| ạ| hộ mình| cảm ơn| please"
ADD = "thêm|tạo|thêm giúp mình|tạo giúp mình|add|add thêm|lên|bổ sung|cho thêm|thêm vào danh sách|ghi thêm|thêm cho mình|tạo mới|tạo cho tôi|note lại|lưu lại"
JOB = "task|việc|công việc|nhiệm vụ|một task|một việc|đầu việc|cái task|todo|1 task|cái việc|lịch"

CT = [  # (weight, template, flags)
    (6, "{T}", {}), (8, "{T} {W}", {}), (8, "{W} {T}", {}), (3, "{W}, {T}", {}), (2, "{T}, {W}", {}), (2, "{T} - {W}", {}), (2, "{W}: {T}", {}),
    (6, "<ADD> <JOB> {T}", {}), (6, "<ADD> <JOB> {T} {W}", {}), (3, "<ADD> <JOB> {W} {T}", {}), (3, "<ADD> <JOB>: {T}", {}), (2, "<ADD> {T} {W}", {}), (2, "<ADD> {T}", {}), (2, "<ADD> <JOB> {T} deadline {W}", {}), (2, "<ADD> <JOB> {T}, hạn {W}", {}), (1, "<ADD> <JOB> {T} hạn chót {W}", {}),
    (3, "mình cần {T} {W}", {}), (2, "cần {T}", {}), (2, "phải {T} {W}", {}), (2, "{W} phải {T}", {}), (2, "{W} mình có {T}", {}), (2, "{W} có {T}", {}), (2, "{W} nhớ {T}", {}), (2, "nhớ {T} {W}", {}), (1, "đừng quên {T}", {}), (1, "tôi muốn {T} {W}", {}), (1, "{W} là {T}", {}), (1, "sếp giao {T} {W}", {}), (1, "khách nhờ {T}", {}), (1, "mẹ dặn {T} {W}", {}), (1, "lát nữa {T}", {}), (1, "tí {T}", {}), (1, "khi nào rảnh thì {T}", {}), (1, "khi nào rảnh {T}", {}), (1, "khi nào rảnh {T}, không gấp", {"p": "low"}), (1, "mai mốt {T}", {}), (1, "mai mốt rảnh thì {T}", {}), (1, "hôm nào {T}", {}), (1, "tí nữa {T}", {}), (1, "lát {T}", {}), (1, "sếp bảo {T} {W}", {}), (1, "vợ nhờ {T} {W}", {}), (1, "sếp kêu {T}", {}), (1, "khách yêu cầu {T} {W}", {}), (1, "{W} đi {T}", {}), (1, "lịch {W}: {T}", {}), (1, "{W} này {T}", {}), (1, "mình cần {T} {W}, nhớ báo trước", {"m": 1}), (1, "{T} {W}, nhớ báo trước cho mình", {"m": 1}), (1, "đặt lịch {T} {W} nhớ nhắc", {"m": 1}), (1, "có thời gian thì {T}", {}), (2, "lên lịch {T} {W}", {}), (2, "đặt lịch {T} {W}", {}), (1, "xếp lịch {T} vào {W}", {}), (1, "việc cần làm: {T}", {}), (1, "todo: {T}", {}), (1, "todo {T} {W}", {}),
    (5, "nhắc <ME>{T} {W}", {"m": 1}), (5, "nhắc <ME>{W} {T}", {"m": 1}), (4, "{W} nhắc <ME>{T}", {"m": 1}), (2, "nhớ nhắc <ME>{T} {W}", {"m": 1}), (2, "nhắc <ME>{T}", {"m": 1}), (2, "{T} {W}, nhắc <ME>trước {B}", {"m": 1}), (0, "", {}),
    (2, "{T} {W} nhắc {B2}", {"m": 1}), (2, "{W} {T}, nhắc {B2}", {"m": 1}), (1, "{W} có {T}, báo <ME>{B2}", {"m": 1}), (2, "<ADD> <JOB> {T} {W} và nhắc {B2}", {"m": 1}), (1, "{T} {W}, nhớ nhắc", {"m": 1}), (1, "{W} {T} nhớ báo mình", {"m": 1}), (1, "báo thức {W} {T}", {"m": 1}), (1, "hẹn {W} nhắc {T}", {"m": 1}), (1, "alo nhắc {T} {W}", {"m": 1}),
    (2, "gấp: {T} {W}", {"p": "high"}), (2, "gấp {T}", {"p": "high"}), (2, "{T} {W} gấp", {"p": "high"}), (2, "{T} {W}, quan trọng", {"p": "high"}), (1, "{T} {W}, việc này rất quan trọng", {"p": "high"}), (1, "{T}, cái này quan trọng", {"p": "high"}), (1, "{T} {W}, quan trọng lắm nha", {"p": "high"}), (1, "{T} rất gấp", {"p": "high"}), (2, "<ADD> <JOB> ưu tiên cao {T} {W}", {"p": "high"}), (1, "<ADD> <JOB> quan trọng: {T}", {"p": "high"}), (1, "{T} {W} ưu tiên cao nhé", {"p": "high"}), (1, "khẩn cấp {T}", {"p": "high"}), (1, "{T} càng sớm càng tốt", {"p": "high"}), (1, "{W} bắt buộc phải {T}, rất quan trọng", {"p": "high"}),
    (2, "<ADD> <JOB> ưu tiên thấp {T}", {"p": "low"}), (1, "{T}, không gấp", {"p": "low"}), (1, "{T} {W}, không quan trọng lắm", {"p": "low"}), (1, "{T} lúc nào cũng được", {"p": "low"}), (1, "không gấp, {T}", {"p": "low"}), (1, "<ADD> <JOB> {T} ưu tiên trung bình", {"p": "medium"}),
    (2, "mỗi ngày {T}", {"r": "daily"}), (2, "{T} mỗi ngày", {"r": "daily"}), (1, "hằng ngày {W} {T}", {"r": "daily"}), (1, "ngày nào cũng {T}", {"r": "daily"}), (1, "nhắc <ME>{T} mỗi ngày {W}", {"r": "daily", "m": 1}), (1, "{T} hàng ngày {W}", {"r": "daily"}), (1, "sáng nào cũng {T}", {"r": "daily"}),
    (2, "mỗi tuần {T}", {"r": "weekly"}), (1, "hàng tuần {T} {W}", {"r": "weekly"}), (1, "{T} hằng tuần", {"r": "weekly"}), (1, "{W} hàng tuần {T}", {"r": "weekly"}), (1, "tuần nào cũng {T} {W}", {"r": "weekly"}),
    (2, "mỗi tháng {T}", {"r": "monthly"}), (1, "{T} hàng tháng", {"r": "monthly"}), (1, "hằng tháng {W} {T}", {"r": "monthly"}), (1, "{T} {W} mỗi tháng", {"r": "monthly"}),
    (3, "<ADD> <JOB> {T} và {T}", {}), (2, "{W} {T}, {T}", {}), (2, "{T} {W}, {T} {W}", {}), (2, "<ADD> {T} {W} và {T} {W}", {}), (2, "việc {W}: {T}, {T}, {T}", {}), (2, "{W} {T} rồi {T}", {}), (1, "{W} {T}, sau đó {T}", {}), (1, "{T}; {T}; {T}", {}), (1, "{W} cần {T} với {T}", {}), (1, "{W} mình cần {T} với {T}", {}), (1, "{T} với {T} {W}", {}), (1, "việc cần làm: {T}, {T}, {T}", {}), (1, "<ADD> <JOB> {T}, {T} và {T}", {}),
]
CT_EN = [
    (5, "{T}", {}), (6, "{T} {W}", {}), (2, "{W} {T}", {}), (4, "add a task to {T}", {}), (4, "add task {T} {W}", {}), (2, "create a task: {T}", {}), (2, "new task {T} {W}", {}), (2, "I need to {T} {W}", {}), (2, "I have to {T}", {}), (1, "todo: {T}", {}), (1, "schedule {T} {W}", {}), (1, "don't forget to {T}", {}), (1, "gotta {T} {W}", {}),
    (4, "remind me to {T} {W}", {"m": 1}), (3, "remind me {W} to {T}", {"m": 1}), (1, "ping me {W} to {T}", {"m": 1}), (1, "{T} {W}, remind me {B2}", {"m": 1}), (1, "remind me to {T}", {"m": 1}),
    (2, "urgent: {T}", {"p": "high"}), (1, "{T} {W}, high priority", {"p": "high"}), (1, "{T} asap", {"p": "high"}), (1, "add a low priority task: {T}", {"p": "low"}), (1, "{T}, no rush", {"p": "low"}),
    (1, "every day {T}", {"r": "daily"}), (1, "{T} every day {W}", {"r": "daily"}), (1, "{T} every week", {"r": "weekly"}), (1, "every week {T}", {"r": "weekly"}), (1, "{T} every month", {"r": "monthly"}), (2, "{T} and {T}", {}), (1, "{W}: {T}, {T}", {}),
]
OTHER = {
    "set_reminder": [("nhắc <ME>{J} {K} {W}", {}), ("nhắc <ME>cái {J} {K} {W}", {}), ("đặt nhắc nhở cho {J} {K} {W}", {}), ("đặt nhắc {J} {K} {W}", {}), ("hẹn giờ nhắc {J} {K} {W}", {}), ("{W} nhắc <ME>{J} {K}", {}), ("tạo nhắc nhở cho {J} {K} lúc {W}", {}), ("bật thông báo cho {J} {K} {W}", {}), ("cài nhắc {W} cho {J} {K}", {}), ("{J} {K} nhắc <ME>{W}", {}), ("thêm nhắc nhở {W} cho {J} {K}", {}), ("E:set a reminder for the task {K} {W}", {}), ("E:remind me about the task {K} {W}", {}), ("E:set a reminder for {K} {W}", {}), ("E:add a reminder to {K} {W}", {})],
    "complete_task": [("xong {K} rồi", {}), ("xong {K}", {}), ("xong {J} {K}", {}), ("xong {J} {K} rồi", {}), ("mình làm xong {K} rồi", {}), ("đã xong {K}", {}), ("đã {T2}", {}), ("đã {T2} rồi", {}), ("vừa {T2} xong", {}), ("{T2} xong rồi", {}), ("{K} xong rồi", {}), ("{K} done", {}), ("done {K}", {}), ("hoàn thành {J} {K}", {}), ("hoàn thành {K}", {}), ("hoàn tất {J} {K}", {}), ("đánh dấu {K} là xong", {}), ("đánh dấu {J} {K} hoàn thành", {}), ("đánh dấu xong {K}", {}), ("tick {K}", {}), ("tick {J} {K} giúp mình", {}), ("check {K} rồi nhé", {}), ("{J} {K} đã hoàn thành", {}), ("mình {T2} rồi", {}), ("gạch {K} khỏi danh sách", {}), ("E:done with {K}", {}), ("E:mark {K} as done", {}), ("E:complete {K}", {}), ("E:finish {K}", {}), ("E:I finished {K}", {}), ("E:{K} is done", {}), ("E:check off {K}", {}), ("E:tick {K}", {})],
    "update_task": [("dời {K} sang {W}", {}), ("dời {J} {K} sang {W}", {}), ("dời {K} qua {W}", {}), ("dời lịch {K} tới {W}", {}), ("chuyển {J} {K} sang {W}", {}), ("chuyển {K} qua {W}", {}), ("chuyển deadline {K} sang {W}", {}), ("đổi deadline {K} thành {W}", {}), ("đổi {K} sang {W}", {}), ("đổi giờ {K} sang {W}", {}), ("đổi lịch {K} qua {W}", {}), ("lùi {K} tới {W}", {}), ("lùi {K} lại {W}", {}), ("lùi lịch {K} lại {W}", {}), ("hoãn {K} đến {W}", {}), ("hoãn {J} {K} tới {W}", {}), ("{K} dời qua {W}", {}), ("{K} chuyển sang {W} nhé", {}), ("{K} đổi thành {W}", {}), ("gia hạn {J} {K} tới {W}", {}), ("sửa hạn {K} thành {W}", {}), ("đẩy {K} lên {W}", {}),
        ("đổi {K} thành ưu tiên cao", {"p": "high"}), ("{J} {K} ưu tiên cao", {"p": "high"}), ("nâng ưu tiên {K} lên cao", {"p": "high"}), ("cho {K} lên ưu tiên cao", {"p": "high"}), ("{J} {K} gấp rồi", {"p": "high"}), ("{K} gấp rồi, đổi ưu tiên giúp mình", {"p": "high"}), ("tăng ưu tiên {J} {K}", {"p": "high"}), ("{J} {K} quan trọng, nâng ưu tiên", {"p": "high"}), ("giảm ưu tiên {K}", {"p": "low"}), ("đặt {K} là quan trọng", {"p": "high"}), ("đổi {K} thành ưu tiên thấp", {"p": "low"}), ("hạ ưu tiên {K} xuống thấp", {"p": "low"}), ("{J} {K} không gấp nữa", {"p": "low"}), ("đặt {J} {K} ưu tiên trung bình", {"p": "medium"}),
        ("mình đang làm {K}", {"s": "in_progress"}), ("đang làm {J} {K}", {"s": "in_progress"}), ("chuyển {K} sang đang làm", {"s": "in_progress"}), ("bắt đầu làm {J} {K} rồi", {"s": "in_progress"}), ("mở lại {J} {K}", {"s": "todo"}), ("mở lại {K}", {"s": "todo"}), ("{K} chưa xong, mở lại", {"s": "todo"}), ("chuyển {K} về cần làm", {"s": "todo"}),
        ("E:move {K} to {W}", {}), ("E:reschedule {K} to {W}", {}), ("E:push {K} to {W}", {}), ("E:postpone {K} until {W}", {}), ("E:change the due date of {K} to {W}", {}), ("E:make {K} high priority", {"p": "high"}), ("E:set {K} to low priority", {"p": "low"}), ("E:I'm working on {K}", {"s": "in_progress"}), ("E:reopen {K}", {"s": "todo"})],
    "start_focus": [("tập trung {D}", {}), ("focus {D}", {}), ("bật focus {D}", {}), ("bật tập trung {D}", {}), ("bắt đầu tập trung {D}", {}), ("bắt đầu focus", {}), ("bật pomodoro", {}), ("pomodoro {D}", {}), ("bắt đầu phiên tập trung {D}", {}), ("vào chế độ tập trung", {}), ("vào focus {D}", {}), ("mở focus mode", {}), ("tập trung làm {K}", {}), ("tập trung {D} làm {K}", {}), ("tập trung {D} cho {J} {K}", {}), ("focus {D} cho {K}", {}), ("focus {K} {D}", {}), ("focus vào {K}", {}), ("làm {K} trong {D}", {}), ("tập trung vào {J} {K} trong {D}", {}), ("cho mình {D} tập trung làm {K}", {}), ("cho mình {D} để tập trung", {}), ("đặt giờ {D} làm {K}", {}), ("hẹn giờ {D} làm {K}", {}), ("hẹn giờ {D} cho {K}", {}), ("giờ tập trung làm {K}", {}), ("vô mode tập trung {D}", {}), ("hẹn {D} tập trung {K}", {}), ("muốn tập trung làm {K}", {}), ("bấm giờ {D}", {}), ("E:focus {D}", {}), ("E:focus for {D}", {}), ("E:start a {D} focus session", {}), ("E:start focus", {}), ("E:start a pomodoro", {}), ("E:focus on {K} for {D}", {}), ("E:{D} focus on {K}", {}), ("E:deep work {D}", {})],
    "break_down": [("chia nhỏ {J} {K}", {}), ("chia nhỏ {K}", {}), ("chia {J} {K} thành các bước", {}), ("chia {K} thành từng bước nhỏ", {}), ("tách {J} {K} ra từng bước", {}), ("tách {K} thành việc nhỏ", {}), ("lên các bước cho {J} {K}", {}), ("lập checklist cho {K}", {}), ("tạo việc con cho {J} {K}", {}), ("{K} cần làm những bước nào, chia ra giúp mình", {}), ("phân nhỏ {J} {K} giúp mình", {}), ("thêm bước cho {J} {K}: {S}, {S}, {S}", {}), ("thêm vào {J} {K} các bước {S}, {S} và {S}", {}), ("{J} {K} gồm {S}, {S}, {S}", {}), ("{J} {K} có các bước {S}, {S} và {S}", {}), ("thêm các bước cho {J} {K}: {S}, {S}", {}), ("chia {K} thành {S}, {S} và {S}", {}), ("checklist {K}: {S}, {S}", {}), ("E:break down {K}", {}), ("E:break {K} into steps", {}), ("E:split {K} into smaller tasks", {}), ("E:add steps to {K}: {ES}, {ES}, {ES}", {})],
    "add_note": [("ghi chú: {C}", {}), ("ghi chú {C}", {}), ("note: {C}", {}), ("note lại {C}", {}), ("note giúp mình {C}", {}), ("tạo ghi chú {C}", {}), ("thêm ghi chú: {C}", {}), ("ghi lại {C}", {}), ("ghi lại giúp mình: {C}", {}), ("lưu ghi chú {C}", {}), ("lưu lại thông tin: {C}", {}), ("viết note {C}", {}), ("ghi vào note: {C}", {}), ("lưu ý tưởng: {C}", {}), ("ghi nhớ là {C}", {}), ("ghi lại là {C}", {}), ("lưu ý: {C}", {}), ("E:jot down {EC}", {}), ("E:jot down: {EC}", {}), ("E:remember that {EC}", {}), ("tạo note mới: {C}", {}), ("E:note: {EC}", {}), ("E:take a note: {EC}", {}), ("E:make a note that {EC}", {}), ("E:write down {EC}", {}), ("E:save a note: {EC}", {})],
    "add_mantra": [("thêm mantra {M}", {}), ("mantra: {M}", {}), ("lưu mantra {M}", {}), ("thêm câu thần chú: {M}", {}), ("đặt mantra là {M}", {}), ("thêm vào mantra: {M}", {}), ("lưu câu khẳng định {M}", {}), ("lưu câu thần chú {M}", {}), ("cho câu này làm mantra: {M}", {}), ("câu này làm mantra nhé: {M}", {}), ("cho {M} vào mantra", {}), ("mantra mới: {M}", {}), ("lấy câu {M} làm mantra", {}), ("E:add mantra {M}", {}), ("E:save mantra: {M}", {}), ("E:new mantra {M}", {})],
    "add_quote": [("thêm trích dẫn {Q}", {}), ("quote: {Q}", {}), ("lưu trích dẫn: {Q}", {}), ("lưu câu nói {Q}", {}), ("thêm câu nói hay: {Q}", {}), ("thêm quote {Q}", {}), ("câu nói: {Q}", {}), ("lưu câu danh ngôn {Q}", {}), ("E:add quote {Q}", {}), ("E:save this quote: {Q}", {})],
}
NONE = "ok|oke|okie|vâng|dạ|không|có|thôi|haha|test|alo|tóm tắt các việc của mình|tóm tắt các task đang mở|tổng kết hôm nay|dịch câu này sang tiếng Nhật: tôi rất vui|dịch giúp câu sau sang tiếng Anh: hẹn gặp lại|xin chào|chào bạn|hi|hello bot|bạn khoẻ không|cảm ơn|cảm ơn bạn nhiều|ok bạn|ừ|được rồi|hay quá|buồn quá|mệt ghê|bạn tên gì|bạn làm được gì|luxe là gì|hướng dẫn mình dùng với|thời tiết hôm nay thế nào|mai có mưa không|giá vàng hôm nay|hôm nay là thứ mấy|mấy giờ rồi|hôm nay mình có việc gì|mình còn bao nhiêu việc|việc nào quan trọng nhất|việc nào trễ hạn|có task nào hôm nay không|tuần này có gì|tóm tắt công việc tuần này|nên ưu tiên việc nào|lên kế hoạch cho ngày hôm nay giúp mình|gợi ý cách làm việc hiệu quả|làm sao để bớt trì hoãn|làm thế nào để dậy sớm|pomodoro là gì|tại sao phải nghỉ giải lao|viết email xin lỗi khách|viết caption cho bài đăng này|dịch sang tiếng Anh giúp mình|dịch câu này: tôi đang bận|kể một câu chuyện|thủ đô của Pháp là gì|1 + 1 bằng mấy|giải thích AI là gì|so sánh iphone và samsung|nấu phở thế nào|có nên học tiếng Nhật không|gợi ý quà cho mẹ|gợi ý tên cho dự án|đọc lại ghi chú giúp mình|note hôm qua mình viết gì|ai là tổng thống Mỹ|bao giờ đến Tết|viết đoạn văn về mùa thu|sửa lỗi chính tả đoạn này|tìm task báo cáo|liệt kê các việc đã xong|mình đã làm gì tuần trước|đang làm gì đó|hôm nay thế nào|task báo cáo còn hạn không|họp team mấy giờ|khi nào phải nộp thuế|tạo ảnh con mèo|bật nhạc đi|mở youtube|đổi hình nền|hi there|how are you|thanks a lot|what can you do|what's the weather|what's due today|summarize my tasks|which task is overdue|how many tasks do I have|help me write an email|translate this to Vietnamese|tell me a joke|what is a mantra|how does pomodoro work|why am I always tired|good morning|who are you|explain quantum computing|plan my day|what should I focus on|is the report done|when is the meeting"
Q_VI = ["{K} xong chưa", "{K} khi nào đến hạn", "{K} làm tới đâu rồi", "có cần {T} không", "{T} thế nào", "làm sao để {T}", "nên {T} khi nào", "hướng dẫn {T}", "tại sao phải {T}", "{W} mình có việc gì", "{W} có lịch gì không", "ai phụ trách {K}", "{T} mất bao lâu", "cách {T} nhanh nhất", "{T} có khó không", "viết giúp mình tin nhắn để {T}", "mấy giờ thì {T}", "tìm giúp mình {J} {K}", "{J} {K} ở đâu", "cho xem {J} {K}"]


WHO_S = "Khách|Khách hàng|Sếp|Anh Tuấn|Chị Mai|Anh Phúc|Team|Cả team|Bên agency|Đối tác|Kế toán|Nhà cung cấp|Nhân viên mới|Mọi người|Ban giám đốc|Bé|Mẹ|Họ|Bên kia|Phòng kinh doanh|Bạn thiết kế|Vợ|Thầy|Ông chủ nhà|Nhà đầu tư|Ứng viên|Bác sĩ"
WHAT_S = "Dự án|Sản phẩm|Cuộc họp|Buổi demo|Doanh thu|Doanh số tháng này|Giá|Chi phí|Website|App|Thời tiết|Kết quả|Bản thiết kế|Hợp đồng|Đơn hàng|Chiến dịch|Lượng truy cập|Ngân sách|Kho|Khu này|Bài viết|Quán cà phê|Máy chủ|Tiến độ|Phản hồi|Lịch học|Đường|Hàng"
ACT_S = "thích|không thích|đồng ý với|chưa đồng ý với|đã duyệt|chưa duyệt|đã ký|đã gửi|đã xem|hỏi về|khen|chê|nói về|quan tâm đến|lo về|phàn nàn về|đang xem|đang làm|đang chờ|quên mất|có|chỉ có|nhắc tới|không hiểu|từ chối|chọn|đang giữ|vừa nhận|đã huỷ|kể về"
BE_S = "ổn|khá tốt|rất tốt|hơi chậm|bị trễ|đẹp|quá cao|giảm nhẹ|tăng mạnh|chưa xong|vẫn vậy|hài lòng|vui lắm|mệt|căng quá|ngon|đông|vắng|đang lỗi|tạm ổn|không như mong đợi|suôn sẻ|đúng kế hoạch|bận cả tuần|đang nghỉ phép|về trễ|đang sửa|hết hàng|còn ít"
PAST = "|||| hôm qua| tuần trước| sáng nay| hôm nay| tháng trước| vừa rồi| tối qua| năm ngoái| tuần này"


def statement(en):
    """Things people write down that nobody has to do."""
    if en:
        return pick([f"{pick('The client|My boss|The team|Anna|Everyone|The vendor|Marketing')} {pick('liked|approved|rejected|asked about|loved|signed|sent|mentioned')} {pick(EN_K)}",
                     f"{pick('The meeting|The demo|The launch|Revenue|Traffic|The budget|The project|The weather')} {pick('went well|was great|is on track|is up 10%|is down a bit|looks good|is late|was cancelled')}{pick('||| yesterday| last week| this month')}"])
    thing = lambda: pick([pick(OBJ[pick("DOC|TECH|MEDIA|THING|BILL")]), wordy(1, 4), f"{pick(OBJ['DOC'])} {pick('mới|cũ|thứ hai|số 2|đầu tiên')}"])
    k = R.random()
    if k < 0.42: return f"{pick(WHO_S)} {pick(ACT_S)} {thing()}{pick(PAST)}"
    if k < 0.62: return f"{pick(WHAT_S)} {pick(PAST).strip()} {pick('||rất |khá |hơi |đang |vẫn ')}{pick(BE_S)}".replace("  ", " ")
    if k < 0.72: return f"{pick(WHO_S)} {pick('|rất |khá |đang |vẫn ')}{pick(BE_S)}{pick(PAST)}"
    if k < 0.84: return f"{pick(WHAT_S)} {pick('đạt|tăng|giảm|còn|là|khoảng|lên|hết')} {R.randint(2, 900)}{pick(' triệu|%| cái| người| đơn|k| tỷ| ngày')}{pick(PAST)}"
    if k < 0.92: return f"{pick('Có|Còn|Đã có|Hiện có')} {R.randint(1, 60)} {pick('khách|đơn|người|lỗi|ứng viên|bình luận|phản hồi|lượt đăng ký')} {wordy(1, 3)}"
    return f"{pick('Mình thấy|Tôi nghĩ|Có vẻ|Hoá ra|Hình như|Nghe nói|Lý do là|Kết luận:|Tóm lại')} {pick(WHAT_S + '|' + WHO_S).lower()} {pick(BE_S)}{pick(PAST)}"


def before():
    n = pick([f"{pick('5|10|15|20|30|45')} phút", f"{pick('5|10|15|30')}p", "1 tiếng", "nửa tiếng", "2 tiếng", "1 giờ", "1 ngày", "một tiếng"])
    return n


def duration(en):
    if en: return pick([f"{pick('10|15|20|25|30|45|50|60|90')} {pick('min|minutes|mins')}", "an hour", "1 hour", "2 hours", f"{pick('25|50')}m", "half an hour"])
    return pick([f"{pick('10|15|20|25|30|40|45|50|60|90')} phút", f"{pick('15|25|30|45|50')}p", f"{pick('25|45')}'", "1 tiếng", "2 tiếng", "1h", "1h30", "nửa tiếng", "1 giờ", "một tiếng", "1 tiếng rưỡi", "hai tiếng"])


def fill(tpl, en):
    tpl = tpl.replace("<ADD>", pick(ADD)).replace("<JOB>", pick(JOB)).replace("<ME>", pick(ME))
    segs = []
    for part in re.split(r"(\{\w+\})", tpl):
        if not part: continue
        m = re.fullmatch(r"\{(\w+)\}", part)
        if not m: segs.append([part, None]); continue
        k = m[1]
        if k == "J": segs.append([pick("task|việc|công việc|nhiệm vụ|cái task|việc|đầu việc"), None]); continue
        val, lab = {
            "T": lambda: (pick(EN_T) if en else title_vi(), "T"), "W": lambda: (when_en() if en else when_vi(), "W"),
            "K": lambda: (pick(EN_K) if en or chance(0.06) else ref_vi(), "K"), "T2": lambda: (title_vi(), "K"),
            "B": lambda: (before(), "B"), "B2": lambda: ((f"{pick('10|15|30')} minutes before" if en else pick(["trước {}", "trước {}", "trước đó {}", "{} trước"]).format(before())), "B"),
            "D": lambda: (duration(en), "D"), "S": lambda: (pick(STEPS) if chance(0.7) else title_vi(), "S"), "ES": lambda: (pick(EN_STEPS), "S"),
            "C": lambda: (note_vi(), "C"), "EC": lambda: (pick(EN_NOTES) if chance(0.5) else f"{pick('ideas for|link to|the|my|new')} {pick(LEX_EN)} {pick(LEX_EN)}", "C"),
            "M": lambda: (pick(MANTRAS) if chance(0.5) else wordy(3, 7), "C"), "Q": lambda: (quote_vi(), "C"),
        }[k]()
        segs.append([val, lab])
    return segs


STRIP = {c: unicodedata.normalize("NFD", c) for c in ""}
def unaccent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
ABBR = [("không", "ko"), ("được", "dc"), ("mình", "mk"), ("với", "vs"), ("khách hàng", "KH"), ("công việc", "cv"), ("người", "ng"), ("anh", "a"), ("em", "e"), ("chị", "c"), ("tiếng Anh", "TA"), ("ngày mai", "mai"), ("báo cáo", "bc"), ("trước", "trc"), ("giúp", "dùm"), ("gì", "j")]


def noise(segs):
    if chance(0.22): segs = [[unaccent(s), l] for s, l in segs]
    elif chance(0.06): segs = [[unaccent(s) if chance(0.5) else s, l] for s, l in segs]
    if chance(0.1):
        a, b = R.choice(ABBR); segs = [[re.sub(rf"(?<!\w){a}(?!\w)", b, s), l] for s, l in segs]
    if chance(0.35): segs = [[s.lower(), l] for s, l in segs]
    elif chance(0.4) and segs[0][0]: segs[0][0] = segs[0][0][0].upper() + segs[0][0][1:]
    if chance(0.05):  # one typo: a dropped or doubled letter
        i = R.randrange(len(segs)); s = segs[i][0]
        if len(s) > 6:
            j = R.randrange(1, len(s) - 1)
            if s[j].isalpha() and s[j - 1].isalpha() and s[j + 1].isalpha(): segs[i][0] = s[:j] + (s[j] * 2 if chance(0.5) else "") + s[j + 1:]
    if chance(0.08): segs.append([pick(".|!|..|. |;"), None])
    return segs


WORD = re.compile(r"[^\W_]+(?:[\u0300-\u036f][^\W_]*)*|[^\w\s]|_")


def words(segs):
    text, spans, pos = "", [], 0
    for s, l in segs:
        if l: spans.append((len(text) + len(s) - len(s.lstrip()), len(text) + len(s.rstrip()), l))
        text += s
    toks = []
    for m in WORD.finditer(text):
        lab = "O"
        for a, b, l in spans:
            if m.start() >= a and m.end() <= b: lab = ("B-" if m.start() == a else "I-") + l
        toks.append((m[0], lab))
    return text, toks


def sample():
    k = R.random()
    en = chance(0.2)
    if k < 0.42:
        intent, bank = "create_task", CT_EN if en else CT
        _, tpl, flags = R.choices(bank, [t[0] for t in bank])[0]
        if "trước {B}" in tpl: tpl = tpl.replace("trước {B}", "{B2}")
        segs = fill(tpl, en)
        if not en and chance(0.35): segs.append([pick(POLITE), None])
        if not en and not flags and chance(0.05): segs.insert(0, [pick("à |ê |bạn ơi |luxbot ơi |bot ơi |ok |nè |này "), None])
    elif k < 0.58:
        intent, flags = "none", {}
        if chance(0.42):
            segs = [[statement(en), None]]
            text, toks = words(noise([list(s) for s in segs]))
            return {"text": text, "intent": intent, "priority": "none", "repeat": "none", "remind": 0, "status": "none", "words": [t for t, _ in toks], "tags": [l for _, l in toks]}
        en = False
        if chance(0.55): segs = [[pick(NONE), None]]
        else: segs = [[s, None] for s, _ in fill(pick(Q_VI), False)]
        if chance(0.4): segs.append([pick("?|?|??| vậy?| thế| nhỉ| nhỉ?| vậy| hả"), None])
    else:
        intent = R.choices(["set_reminder", "complete_task", "update_task", "start_focus", "break_down", "add_note", "add_mantra", "add_quote"], [5, 9, 10, 7, 5, 6, 2.5, 2.5])[0]
        tpl, flags = R.choice(OTHER[intent])
        en = tpl.startswith("E:")
        segs = fill(tpl[2:] if en else tpl, en)
        if not en and segs[-1][1] != "C" and chance(0.3): segs.append([pick(POLITE), None])
    text, toks = words(noise([list(s) for s in segs]))
    return {"text": text, "intent": intent, "priority": flags.get("p", "none"), "repeat": flags.get("r", "none"), "remind": int(flags.get("m", 0)), "status": flags.get("s", "none"), "words": [t for t, _ in toks], "tags": [l for _, l in toks]}


if __name__ == "__main__":
    out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    R.seed(seed)
    seen = set()
    with open(out, "w") as f:
        while len(seen) < n:
            row = sample()
            if not row["words"] or len(row["words"]) > 60 or (row["text"], row["intent"]) in seen: 
                if row["intent"] in ("none", "start_focus") and chance(0.02): f.write(json.dumps(row, ensure_ascii=False) + "\n")
                continue
            seen.add((row["text"], row["intent"]))
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
