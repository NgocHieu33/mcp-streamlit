-- Xóa bảng cũ nếu tồn tại
DROP TABLE IF EXISTS sinhvien_doan CASCADE;

-- Tạo bảng sinhvien_doan
CREATE TABLE sinhvien_doan (
    id SERIAL PRIMARY KEY,
    masinhvien VARCHAR(20),
    hotensinhvien VARCHAR(100),
    malop VARCHAR(50),
    tendoan_vi TEXT,
    tendoan_en TEXT,
    gvhd VARCHAR(100),
    sdt VARCHAR(20)
);

-- Insert dữ liệu (20 records)
INSERT INTO sinhvien_doan (id, masinhvien, hotensinhvien, malop, tendoan_vi, tendoan_en, gvhd, sdt) VALUES
(1, '2121050916', 'Nguyễn Thị Diệu Linh', 'DCCTCT66_09A', 'Nghiên cứu và triển khai kiểm thử tự động cho Web tìm đối đá bóng', 'Research and implement automated testing for the soccer match search web.', 'Vương Thị Như Quỳnh', '0865474691'),
(2, '2121050311', 'Quách Thị Thanh Loan', 'DCCTCT66_09E', 'Xây dựng hệ thống quản lý tour du lịch trong nước', 'Building a domestic tour management system', 'Đào Thị Thu Vân', '0345900544'),
(3, '2121050623', 'Lê Xuân Hùng', 'DCCTCT66_09E', 'Xây dựng hệ thống đặt vé tàu hoả trực tuyến tích hợp ví điện tử và bảo mật giao dịch', 'Building an online train ticket booking system integrating e-wallet and transaction security', 'Dương Chí Thiện', '0397587203'),
(4, '2121051484', 'Trần Thị Hồng', 'DCCTCT66_09D', 'Kiểm thử thủ công web LMS về chức năng khóa học của tôi và chức năng cấp chứng chỉ', 'Manual testing of LMS Web for My Courses functionality and Certificate Issuance functionality', 'Đào Thị Thu Vân', '0923015536'),
(5, '2121050684', 'Nguyễn Thị Hoa', 'DCCTCT66_09D', 'Xây dựng Website tìm kiếm việc làm trực tuyến', 'Building an Online Job Search Website', 'Đào Thị Thu Vân', '0705026708'),
(6, '2121050956', 'Ngô Thị Quyên', 'DCCTCT66_09C', 'Thiết kế và phát triển ứng dụng thiết bị di động Shopee Food', 'Design and Development of the Shopee Food Mobile Application ', 'Vương Thị Như Quỳnh', '0364852426'),
(7, '2121050579', 'Bùi Hữu Thương', 'DCCTCT66_09B', 'ứng dụng chatbox tư vấn khách hàng về cửa hàng bán giày đá bóng', 'Chatbox application to advise customers about soccer shoe stores', 'Đào Thị Thu Vân', '0347024345'),
(8, '2121050579', 'Lê Thị Hậu', 'DCCTCT66_09C', 'Phân tích thiết kế và kiểm thử API tự động website tìm việc VietJobs bằng công cụ Postman', 'Analysis Design and Automated API Testing of the VietJobs Job Search Website Using Postman', 'Dương Chí Thiện', '0869453626'),
(9, '2121050698', 'Nguyễn Thị Thu Hằng', 'DCCTCT66_09D', 'Xây dựng website giới thiệu và bán sách online cho Nhà sách Đại Việt', 'Building an Online Bookstore Website for Dai Viet Bookstore', 'Đào Thị Thu Vân', '0961665907'),
(10, '2121050410', 'Lê Thị Khánh Linh', 'DCCTCT66_09B', 'Ứng Dụng Web Tạo Slide Bằng Trí Tuệ Nhân Tạo', 'Web Application Create Slides Using Artificial Intelligence', 'Vương Thị Như Quỳnh', '0866914450'),
(11, '2121050216', 'Nguyễn Đức Ngọc', 'DCCTCT66_09E', 'Nghiên cứu xây dựng hệ thống quản lý và giám sát phòng tập gym', 'Research and Development of a Gym Management and Monitoring System', 'Bùi Thị Vân Anh', '0352888203'),
(12, '2121050199', 'Trần Tiến Đạt', 'DCCTCT66_09C', 'Xây dựng hệ thống quản lý chấm công và tính lương nhân viên cửa hàng cafe Highlands', 'Build an employee attendance management and payroll system for the Highlands Coffee shop', 'Bùi Thị Vân Anh', '0988148010'),
(13, '2121050226', 'Đỗ Anh Quân', 'DCCTCT66_09C', 'Nghiên cứu xây dựng hệ thống quản lý kho sản phẩm cho cừa hàng winmart', 'Research on building a product management system for winmart stores', 'Bùi Thị Vân Anh', '0862660783'),
(14, '2121050204', 'Đỗ Tuấn Anh', 'DCCTCT66_09C', 'Xây dựng hệ thống quản lý nhân sự cho công ty TNHH thương mại cổ phần TA', 'Building a human resource management system for TA Joint Stock Trading Company Limited', 'Bùi Thị Vân Anh', '0845508566'),
(15, '2121051386', 'Nguyễn Ngọc Mạnh', 'DCCTCT66_09B', 'Xây dựng hệ thống quản lý cửa hàng kinh doanh thiết bị điện tử tích hợp thanh toán online', 'Building an electronic device business management system integrated online payment', 'Dương Chí Thiện', '0395833341'),
(16, '2121050406', 'Đào Quốc Đạt', 'DCCTCT66_09A', 'Xây dựng website đặt vé xem phim online', 'Build a website to book movie tickets online', 'Vương Thị Như Quỳnh', '0328491281'),
(17, '2121051478', 'Nghiêm Thị Kiều Oanh', 'DCCTCT66_09A', 'Thiết kế và triển khai bộ kịch bản kiểm thử chức năng cho hệ thống web quản lý nhân sự', 'Design and Implementation of Functional Test Scenarios for a Human Resource Management Web System', 'Vương Thị Như Quỳnh', '0961134916'),
(18, '2121050302', 'Hy Quang Hà', 'DCCTCT66_09C', 'Nghiên cứu, xây dựng các Add-On phục vụ cho sản xuất, mua hàng và tích hợp vào hệ thống SAP Business One', 'Research and build Add-Ons for production, purchasing and integration into SAP Business One', 'Vương Thị Như Quỳnh', '0973743962'),
(19, '2121051142', 'Lê Thị Huyền', 'DCCTCT66_09B', 'Kiểm thử website nông sản bưu điện bằng phương pháp kiểm thử tự động', 'Automated Testing of the Agricultural Post Office Website', 'Vũ Lan Phương', '0379601013'),
(20, '2121050223', 'Hoàng Ngọc Bảo Long', 'DCCTCT66_09B', 'Xây dựng website quản lý siêu thị', 'building a psychological therapist matching system – therapymatch', 'Bùi Thị Vân Anh', '0967455138');
