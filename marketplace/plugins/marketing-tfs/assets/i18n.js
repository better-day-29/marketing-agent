(function () {
  'use strict';
  const messages = {
    language: ['Ngôn ngữ giao diện', 'Interface language'],
    brand: ['Tên thương hiệu', 'Brand name'],
    brandPlaceholder: ['Nhập tên mới hoặc chọn thương hiệu đã lưu', 'Enter a new name or choose a saved brand'],
    context: ['Thông tin thương hiệu và các kênh của bạn', 'Your brand and marketing channels'],
    contextPlaceholder: ['Sản phẩm, dịch vụ, khách hàng, điểm khác biệt…\nDán link fanpage, Instagram, TikTok hoặc website tại đây.', 'Products, services, customers, and what makes your brand stand out…\nPaste links to your Facebook page, Instagram, TikTok, or website.'],
    analyzeBrand: ['Phân tích và lưu thương hiệu', 'Analyze and save brand'],
    loadBrand: ['Đọc hồ sơ đã lưu', 'Load saved profile'],
    brandPrivacy: ['Chỉ dùng thông tin bạn cung cấp và nguồn công khai truy cập được. Không cần mật khẩu hay mã truy cập.', 'Uses the information you provide and accessible public sources. No passwords or access codes are needed.'],
    requestHeading: ['Yêu cầu', 'Request'],
    capabilities: ['Các chức năng Marketing TFs', 'Marketing TFs features'],
    workflow: ['Bạn muốn thực hiện việc gì?', 'What would you like to do?'],
    campaign: ['Lập kế hoạch nội dung cho một hoặc nhiều chiến dịch', 'Plan content for one or more campaigns'],
    request: ['Yêu cầu của bạn', 'Your request'],
    requestPlaceholder: ['Thử yêu cầu nghiên cứu quảng cáo đối thủ và đề xuất ba hướng phù hợp với thương hiệu của bạn.', 'Ask for advertising ideas from competitor research and three directions for your brand.'],
    subject: ['Chủ đề / sản phẩm cần quảng cáo', 'Topic or product to advertise'],
    subjectPlaceholder: ['Bạn muốn giới thiệu điều gì?', 'What would you like to promote?'],
    platform: ['Nền tảng dự kiến sử dụng', 'Platform'],
    platformPlaceholder: ['Facebook, TikTok, Instagram…', 'Facebook, TikTok, Instagram…'],
    audience: ['Đối tượng muốn tiếp cận', 'Target audience'],
    audiencePlaceholder: ['Ai sẽ đọc hoặc xem quảng cáo?', 'Who will see or read the ad?'],
    assetMode: ['Bạn muốn dùng tư liệu như thế nào?', 'How would you like to use your media?'],
    ideas: ['Chỉ nghiên cứu / lên ý tưởng, giữ nguyên tư liệu', 'Research and brainstorm using the original media as is'],
    generate: ['Nhờ AI tạo tư liệu mới', 'Create new media with AI'],
    edit: ['Nhờ AI chỉnh tư liệu gốc của tôi', 'Edit my original media with AI'],
    mediaType: ['Định dạng cần làm', 'Media format'],
    mediaTypePlaceholder: ['Chọn định dạng', 'Choose a format'],
    image: ['Ảnh', 'Image'],
    video: ['Video', 'Video'],
    both: ['Ảnh và video', 'Image and video'],
    design: ['Hướng thiết kế / chỉnh sửa', 'Design or editing direction'],
    designPlaceholder: ['Phong cách, màu sắc, bố cục, điểm cần giữ hoặc chỉnh…', 'Style, color, layout, and what to keep or change…'],
    images: ['Ảnh gốc', 'Original images'],
    videos: ['Video gốc', 'Original videos'],
    optional: ['tùy chọn', 'optional'],
    chooseImages: ['Chọn ảnh', 'Choose images'],
    chooseVideos: ['Chọn video', 'Choose videos'],
    imagesHint: ['PNG, JPG, WebP, GIF · tối đa 10 MB/ảnh', 'PNG, JPG, WebP, GIF · up to 10 MB per image'],
    videosHint: ['MP4, MOV, WebM · tối đa 32 MB/video', 'MP4, MOV, WebM · up to 32 MB per video'],
    fileInitial: ['Tệp chỉ được gửi khi bạn bấm Gửi yêu cầu.', 'Files are uploaded when you select Send request.'],
    mediaHint: ['Trợ lý dùng các công cụ có trong cuộc chat này và sẽ báo nếu thiếu công cụ để xử lý video.', 'The assistant uses the tools available in this chat and will tell you if it cannot work with video.'],
    submit: ['Gửi yêu cầu', 'Send request'],
    connecting: ['Đang kết nối với cuộc chat…', 'Connecting to this chat…'],
    connected: ['Đã kết nối với cuộc chat. Chọn thương hiệu để bắt đầu.', 'Connected. Choose a brand to get started.'],
    disconnected: ['Chưa kết nối được với cuộc chat. Thử mở lại bảng hoặc sử dụng các chức năng trong chat.', 'Could not connect to this chat. Reopen the panel or use the features directly in chat.'],
    unsupportedHost: ['Cuộc chat này chưa hỗ trợ gửi yêu cầu từ bảng. Hãy yêu cầu trợ lý thực hiện trực tiếp trong chat.', 'This chat cannot send requests from the panel. Ask the assistant directly in chat.'],
    review: ['Duyệt', 'Review'],
    reviewHint: ['Giữ phương án phù hợp, chỉnh tiếp những gì chưa đúng.', 'Choose the options you want to keep or revise.'],
    emptyResults: ['Chưa có phương án. Sau khi xử lý yêu cầu, trợ lý sẽ đưa kết quả vào đây.', 'No options yet. The assistant will add results here when the request is complete.'],
    emptyBrandResults: ['Chưa có phương án cho thương hiệu đang chọn.', 'There are no options for the selected brand yet.'],
    revision: ['Điều bạn muốn chỉnh thêm', 'What would you like to change?'],
    revisionPlaceholder: ['Chọn phương án rồi mô tả phần muốn thay đổi.', 'Select options and describe what you want to change.'],
    revise: ['Yêu cầu chỉnh sửa', 'Request revision'],
    approvalInChat: ['Yêu cầu trợ lý duyệt phương án đã chọn trong chat.', 'Ask the assistant in chat to approve the selected options.'],
    approvalByTitle: ['Ghi tên phương án muốn duyệt khi nhắn cho trợ lý trong chat.', 'Mention the option titles you want to approve in chat.'],
    mediaLoading: ['Đang tải tư liệu…', 'Loading media…'],
    mediaDecodeError: ['Không mở được tư liệu. Bạn có thể yêu cầu trợ lý kiểm tra tệp trong chat.', 'Could not open this media. You can ask the assistant to check the file in chat.'],
    previewFailed: ['Không xem được tư liệu.', 'Could not preview this media.'],
    noBrandFiles: ['Chưa chọn tư liệu cho thương hiệu này.', 'No media selected for this brand.'],
    noFiles: ['Chưa chọn tư liệu.', 'No media selected.'],
    pendingFiles: ['{names} · chưa gửi', '{names} · pending upload'],
    sentFile: ['Đã gửi 1 tệp cho yêu cầu này.', '1 file uploaded for this request.'],
    sentFiles: ['Đã gửi {count} tệp cho yêu cầu này.', '{count} files uploaded for this request.'],
    noUploadedFiles: ['Yêu cầu này không có tư liệu đính kèm.', 'This request has no media attached.'],
    loadedBrand: ['Đã đọc hồ sơ {brand}.', 'Loaded the profile for {brand}.'],
    brandRequired: ['Hãy nhập tên và thông tin thương hiệu trước.', 'Enter your brand name and details first.'],
    brandSaved: ['Đã lưu hồ sơ và gửi yêu cầu phân tích cho trợ lý.', 'Brand profile saved and analysis request sent to the assistant.'],
    requiredFields: ['Hãy bổ sung các trường sau để tiếp tục\n{listedFields}', 'Complete these fields to continue\n{listedFields}'],
    missingFields: ['Cần bổ sung {joinedFields}.', 'The request still needs {joinedFields}.'],
    requestSent: ['Đã gửi yêu cầu. Trợ lý sẽ xử lý trong chat và đưa phương án vào phần Duyệt.', 'Request sent. The assistant will work in chat and add the results under Review.'],
    revisionRequired: ['Chọn phương án và mô tả điều cần chỉnh.', 'Select at least one option and describe what needs to change.'],
    revisionSent: ['Đã gửi yêu cầu chỉnh sửa cho trợ lý.', 'Revision request sent to the assistant.'],
    badFileSize: ['Kiểm tra dung lượng của {name}. Ảnh tối đa 10 MB, video tối đa 32 MB.', 'Check the size of {name}. Images can be up to 10 MB and videos up to 32 MB.'],
    fileNotConfirmed: ['Chưa nhận được xác nhận gửi tệp {name}.', 'Upload was not confirmed for {name}.'],
    readFileError: ['Không đọc được tệp {name}. Hãy chọn lại tệp.', 'Could not read {name}. Choose the file again.'],
    rejected: ['Cuộc chat chưa chấp nhận thao tác. Thử lại hoặc yêu cầu trợ lý trong chat.', 'This chat did not accept the action. Try again or ask the assistant in chat.'],
    toolFailed: ['Thao tác chưa hoàn tất. Thử lại hoặc yêu cầu trợ lý trong chat.', 'The action could not be completed. Try again or ask the assistant in chat.'],
    hostTimeout: ['Chưa nhận được xác nhận từ cuộc chat. Kiểm tra trạng thái trong chat trước khi thử lại.', 'The chat did not confirm the action. Check its status in chat before trying again.'],
    badToolResponse: ['Kết quả chức năng không hợp lệ.', 'The tool returned an invalid response.'],
    requestPrompt: ['@MarketingTFs Thực hiện yêu cầu từ bảng Marketing TFs. Trả lời bằng tiếng Việt.', '@MarketingTFs Carry out the request from the Marketing TFs panel. Respond in English.'],
    ideasPrompt: ['Không tạo hoặc chỉnh sửa ảnh/video. Giữ nguyên tư liệu. Chỉ nghiên cứu, lên ý tưởng hoặc viết nội dung theo yêu cầu.', 'Keep the original assets unchanged. Research, brainstorm, or write copy as requested without generating or editing image or video files.'],
    mediaPrompt: ['Kiểm tra công cụ ảnh/video thực sự có trong cuộc chat trước khi hứa tạo hoặc chỉnh tư liệu.', 'Check which image and video tools are available in this chat before promising to create or edit media.'],
    resultPrompt: ['Chỉ xử lý yêu cầu này. Không đăng bài, hẹn giờ hoặc chạy quảng cáo. Khi xong, gọi show_results cho đúng session_id và request_id để tôi chọn phương án.', 'Work on this request only. Do not publish, schedule, or run ads. When finished, call show_results with the correct session_id and request_id so I can choose an option.'],
    analysisPrompt: ['@MarketingTFs Phân tích hồ sơ thương hiệu tôi vừa lưu. Tổng hợp dữ liệu, kiểm tra nguồn công khai khi phù hợp và hỏi phần còn thiếu. Trả lời bằng tiếng Việt. Chưa tạo chiến dịch hoặc chỉnh tư liệu.', '@MarketingTFs Analyze the brand profile I just saved. Summarize the information, check public sources as appropriate, and ask for any missing details. Respond in English. Wait for a separate request before creating a campaign or editing media.'],
    revisionPrompt: ['@MarketingTFs Chỉnh các phương án được chọn rồi gọi show_results để tôi duyệt lại. Trả lời bằng tiếng Việt.', '@MarketingTFs Revise the selected options and call show_results so I can review them again. Respond in English.'],
    'field.brand': ['Tên thương hiệu', 'Brand name'],
    'field.request': ['Yêu cầu', 'Request'],
    'field.subject': ['Chủ đề quảng cáo', 'Advertising topic'],
    'field.platform': ['Nền tảng dự kiến sử dụng', 'Platform'],
    'field.audience': ['Đối tượng mục tiêu', 'Target audience'],
    'field.media_type': ['Định dạng ảnh / video', 'Image or video format'],
    'field.design': ['Hướng thiết kế / chỉnh sửa', 'Design or editing direction'],
    'field.assets': ['Tư liệu gốc cần chỉnh', 'Original media to edit']
  };

  const workflows = {
    brand: [
      ['Thiết lập thương hiệu', 'Set up your brand'],
      ['Lưu sản phẩm, khách hàng mục tiêu, thị trường và mục tiêu marketing.', 'Save products, target customers, markets, and marketing goals.']
    ],
    account_health: [
      ['Đánh giá tình trạng tài khoản', 'Review account health'],
      ['Phân tích dữ liệu bạn cung cấp, chỉ ra điểm thiếu và vấn đề cần kiểm tra.', 'Analyze the data you provide and flag gaps and issues to investigate.']
    ],
    competitor_ads: [
      ['Nghiên cứu quảng cáo đối thủ', 'Research competitor ads'],
      ['Tìm quảng cáo công khai và rút ra ý tưởng phù hợp khi có công cụ web.', 'Find public ads and draw ideas for your brand when web tools are available.']
    ],
    positioning: [
      ['Phân tích định vị', 'Analyze positioning'],
      ['So sánh thông điệp, khách hàng mục tiêu và điểm khác biệt.', 'Compare messaging, target audiences, and what sets each brand apart.']
    ],
    competitor: [
      ['Phân tích đối thủ', 'Analyze competitors'],
      ['Bóc tách nội dung, ưu đãi và hành trình chuyển đổi từ bằng chứng.', 'Review competitor content, offers, and conversion journeys using available evidence.']
    ],
    ad_report: [
      ['Phân tích báo cáo quảng cáo', 'Analyze ad reports'],
      ['Đọc CSV đã chuẩn hóa, tính chỉ số và nhận xét hiệu quả.', 'Read normalized CSV reports, calculate metrics, and assess performance.']
    ],
    campaign_changes: [
      ['Đề xuất điều chỉnh chiến dịch', 'Suggest campaign changes'],
      ['Đề xuất ngân sách, nội dung hoặc cách thử nghiệm để bạn duyệt.', 'Suggest budgets, content, or tests for you to review.']
    ],
    reviews: [
      ['Phân tích đánh giá khách hàng', 'Analyze customer reviews'],
      ['Tổng hợp nhu cầu, phàn nàn và cách diễn đạt từ đánh giá.', 'Summarize customer needs, complaints, and the language customers use.']
    ],
    production: [
      ['Sản xuất nội dung quảng cáo', 'Produce ad content'],
      ['Viết bài, ý tưởng, yêu cầu thiết kế. Dùng công cụ ảnh/video có trong cuộc chat.', 'Write copy, explore ideas, and draft design briefs. Use the image and video tools available in this chat.']
    ]
  };

  const toolErrors = new Map([
    ['Thiếu trường bắt buộc.', ['Thiếu trường bắt buộc.', 'A required field is missing.']],
    ['Trường văn bản không hợp lệ hoặc quá dài.', ['Trường văn bản không hợp lệ hoặc quá dài.', 'A text field is invalid or too long.']],
    ['Mã phiên không hợp lệ.', ['Mã phiên không hợp lệ.', 'This session is invalid.']],
    ['Phiên không còn tồn tại. Hãy bấm Bắt đầu lại.', ['Phiên không còn tồn tại. Hãy mở lại bảng.', 'This session has expired. Reopen the panel.']],
    ['Yêu cầu đã thay đổi. Không thể dùng kết quả cũ.', ['Yêu cầu đã thay đổi. Hãy kiểm tra phương án mới nhất.', 'The request has changed. Check the latest options.']],
    ['Tư liệu không thuộc phiên này.', ['Tư liệu không thuộc phiên này.', 'This media does not belong to this session.']],
    ['Tư liệu không thuộc phiên này. Hãy đính kèm lại.', ['Tư liệu không thuộc phiên này. Hãy đính kèm lại.', 'This media does not belong to this session. Attach it again.']],
    ['Chỉ hỗ trợ PNG, JPEG, WebP, GIF, MP4, MOV và WebM.', ['Chỉ hỗ trợ PNG, JPEG, WebP, GIF, MP4, MOV và WebM.', 'Supported formats include PNG, JPEG, WebP, GIF, MP4, MOV, and WebM.']],
    ['Tệp đính kèm không hợp lệ.', ['Tệp đính kèm không hợp lệ.', 'The attachment is invalid.']],
    ['Tệp quá lớn hoặc nội dung không khớp định dạng. Ảnh tối đa 10 MB, video tối đa 32 MB.', ['Tệp quá lớn hoặc nội dung không khớp định dạng. Ảnh tối đa 10 MB, video tối đa 32 MB.', 'The file is too large or its contents do not match its format. Images can be up to 10 MB and videos up to 32 MB.']],
    ['Phiên đã đạt giới hạn tư liệu. Hãy tạo phiên mới.', ['Phiên đã đạt giới hạn tư liệu. Hãy tạo phiên mới.', 'This session has reached its attachment limit. Start a new session.']],
    ['Ten thuong hieu khong hop le', ['Tên thương hiệu không hợp lệ.', 'The brand name is invalid.']],
    ['Thuong hieu chua duoc tao', ['Thương hiệu này chưa có hồ sơ đã lưu.', 'This brand has no saved profile.']],
    ['Không thể đọc hoặc lưu dữ liệu. Kiểm tra quyền truy cập.', ['Không thể đọc hoặc lưu dữ liệu. Kiểm tra quyền truy cập.', 'Could not read or save the data. Check access permissions.']]
  ]);

  const normalizeLanguage = value => value === 'en' ? 'en' : 'vi';
  const languageIndex = language => normalizeLanguage(language) === 'en' ? 1 : 0;

  function translate(language, key, values = {}) {
    if (!Object.hasOwn(messages, key)) return '';
    return messages[key][languageIndex(language)].replace(/\{(\w+)\}/g, (_, name) => {
      if (name === 'listedFields' || name === 'joinedFields') {
        const fields = values.fields.map(field => translate(language, 'field.' + field) || field);
        return name === 'listedFields' ? fields.map(field => '• ' + field).join('\n') : fields.join(', ');
      }
      return values[name] ?? '';
    });
  }

  function capability(language, item) {
    if (!Object.hasOwn(workflows, item.id)) return item;
    const [title, description] = workflows[item.id];
    const index = languageIndex(language);
    return { title: title[index], description: description[index] };
  }

  function translateToolError(language, message) {
    return toolErrors.get(message)?.[languageIndex(language)];
  }

  const api = { normalizeLanguage, translate, capability, translateToolError };
  if (typeof module !== 'undefined') module.exports = api;
  else globalThis.MarketingTFsI18n = api;
})();
