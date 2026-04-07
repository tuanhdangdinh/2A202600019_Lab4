**1. Thiết lập Persona (Nhân vật)**

- 
   **Lý do:** Định hình cách hành xử và thái độ của Agent. Việc yêu cầu Agent đóng vai một "người bạn" giúp câu trả lời tự nhiên, không máy móc, đúng với bối cảnh của startup TravelBuddy.
   

**2. Nhóm quy tắc vận hành (Logic vận hành)**

Các quy tắc này được thiết kế để Agent biết khi nào nên hành động và khi nào nên dừng lại:

- 
   **Rule 2 (Trả lời trực tiếp):** Nhắm tới **Test 1**. Agent cần phân biệt được câu chào hỏi xã giao với yêu cầu công việc để tránh gọi Tool lãng phí API và thời gian xử lý.
   

- 
   **Rule 3 (Hỏi lại khi thiếu thông tin):** Nhắm tới **Test 4**. Để gọi Tool chính xác (như tìm khách sạn tại đâu, bao nhiêu tiền), Agent cần dữ liệu đầu vào chuẩn. Nếu Agent tự "đoán" thông tin, kết quả trả về sẽ sai lệch so với mong muốn của người dùng.
   

- 
   **Rule 4 (Quy trình trọn gói - Chaining):** Đây là quy tắc quan trọng nhất để vượt qua **Test 3**.
   

- - Agent phải biết kết hợp thông tin từ nhiều nguồn để đưa ra gợi ý tối ưu.
     
  - Việc quy định trình tự: **Vé máy bay → Khách sạn → Tính toán ngân sách** giúp Agent thực hiện đúng kỹ thuật "Multi-step Tool Chaining" (kết quả Tool này là đầu vào Tool kia) .
     

**3. Nhóm quy tắc bảo mật (Guardrails)**

- 
   **Constraints (Ràng buộc):** Nhắm tới **Test 5**.
   

- - Trong thực tế, AI Agent có thể bị lợi dụng để làm những việc ngoài chuyên môn.
  - Việc ép Agent từ chối viết code hay giải bài tập giúp hệ thống luôn an toàn và đi đúng mục tiêu kinh doanh của ứng dụng du lịch.
     



**4. Định dạng phản hồi (Response Format)**

- 
   **Lý do:** Tạo sự chuyên nghiệp và dễ đọc cho người dùng .
   
- Cấu trúc rõ ràng giúp người dùng nhanh chóng nắm bắt được các thông tin quan trọng nhất: **Chuyến bay, Khách sạn và Tổng chi phí** .
   
- Thẻ Gợi ý thêm giúp Agent thể hiện sự "am hiểu" đã được định nghĩa trong Persona.