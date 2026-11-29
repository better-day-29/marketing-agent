"""Brief rules shared by the service's request boundary."""
CAPABILITIES = [
    ('brand', 'Thiết lập thương hiệu', 'Lưu sản phẩm, khách hàng mục tiêu, thị trường và mục tiêu marketing.'),
    ('account_health', 'Đánh giá tình trạng tài khoản', 'Phân tích dữ liệu bạn cung cấp, chỉ ra điểm thiếu và vấn đề cần kiểm tra.'),
    ('competitor_ads', 'Nghiên cứu quảng cáo đối thủ', 'Tìm quảng cáo công khai và rút ra ý tưởng phù hợp khi có công cụ web.'),
    ('positioning', 'Phân tích định vị', 'So sánh thông điệp, khách hàng mục tiêu và điểm khác biệt.'),
    ('competitor', 'Phân tích đối thủ', 'Bóc tách nội dung, ưu đãi và hành trình chuyển đổi từ bằng chứng.'),
    ('ad_report', 'Phân tích báo cáo quảng cáo', 'Đọc CSV đã chuẩn hóa, tính chỉ số và nhận xét hiệu quả.'),
    ('campaign_changes', 'Đề xuất điều chỉnh chiến dịch', 'Đề xuất ngân sách, nội dung hoặc cách thử nghiệm để bạn duyệt.'),
    ('reviews', 'Phân tích đánh giá khách hàng', 'Tổng hợp nhu cầu, phàn nàn và cách diễn đạt từ đánh giá.'),
    ('production', 'Sản xuất nội dung quảng cáo', 'Viết bài, ý tưởng, yêu cầu thiết kế; dùng công cụ ảnh/video có trong phiên chat.'),
]


def validate_brief(data):
    if data.get('workflow') not in {item[0] for item in CAPABILITIES} | {'campaign'}:
        raise ValueError('Chức năng không hợp lệ.')
    mode = data.get('asset_mode', 'ideas')
    if mode not in ('ideas', 'generate', 'edit'):
        raise ValueError('Cách sử dụng tư liệu không hợp lệ.')
    required = ['brand', 'request']
    if data['workflow'] in ('campaign', 'production'):
        required += ['subject', 'platform', 'audience']
    if mode in ('generate', 'edit'):
        required += ['media_type', 'design']
    missing = [field for field in required if not data.get(field, '').strip()]
    if mode == 'edit' and not data.get('asset_ids'):
        missing.append('assets')
    if data.get('media_type', '') not in ('', 'image', 'video', 'both'):
        raise ValueError('Loại tư liệu không hợp lệ.')
    return missing
