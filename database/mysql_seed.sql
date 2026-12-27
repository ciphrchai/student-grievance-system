-- ============================================================================
-- Seed Data for Student Grievance and Complaint Management System
-- Dataset: 5 Departments, 100 Students (primary sample user: Chaitanya Thakur),
--          6 Categories, 5 Staff (1 Admin + 4 Staff), 10 Complaints (#1-#10),
--          plus Complaint_Support likes & resolution confirmations (70% rule).
--
-- Demo Passwords (Werkzeug PBKDF2-SHA256):
--   Student (Chaitanya Thakur: 1BY25CS079 / chaitanya.1by25cs079@bmsit.in) : Student@123
--   Staff   (Prof. Vikram Shetty: EMP002 / vikram.shetty@bmsit.in)         : Staff@123
--   Admin   (Dr. Arunakumari B N: EMP001 / admin@bmsit.in)                 : Admin@123
-- ============================================================================

USE grievance_db;

-- 1. Departments (5)
INSERT INTO Department (dept_id, dept_name, hod_name, building_block) VALUES
(1, 'Computer Science & Engineering', 'Dr. Satish Kumar T', 'Block A'),
(2, 'Information Science & Engineering', 'Dr. Rajeshwari M', 'Block B'),
(3, 'Electronics & Communication', 'Dr. Pradeep Kumar', 'Block C'),
(4, 'Mechanical Engineering', 'Dr. Ramesh Babu', 'Workshop Block'),
(5, 'Civil Engineering', 'Dr. Kavitha S', 'Block D');

-- 2. Categories (6)
INSERT INTO Category (category_id, category_name, description, priority_level, sla_hours) VALUES
(1, 'Academics', 'Classes, labs, syllabus and timetable issues', 'Medium', 48),
(2, 'Hostel', 'Hostel rooms, drinking water, geyser and mess issues', 'High', 24),
(3, 'IT & Network', 'Campus Wi-Fi, lab systems and software installation', 'High', 12),
(4, 'Infrastructure', 'Classrooms, projectors, fans, benches and lights', 'Medium', 36),
(5, 'Library', 'Books, reading room and e-journal access', 'Low', 72),
(6, 'Examination', 'Internal marks, hall tickets and exam schedule', 'Critical', 24);

-- 3. Staff & Admin (5)
INSERT INTO Staff (staff_id, employee_code, name, email, password_hash, role, designation, dept_id) VALUES
(1, 'EMP001', 'Dr. Arunakumari B N', 'admin@bmsit.in', 'pbkdf2:sha256:1000000$r6dN9VMwcsgUhilW$a3eba36a5074439ff840c1a0c77d1161a5e01c68109fb92117e002f6023ab59e', 'Admin', 'Grievance Coordinator', 1),
(2, 'EMP002', 'Prof. Vikram Shetty', 'vikram.shetty@bmsit.in', 'pbkdf2:sha256:1000000$xOQrMxuJEmokGPRa$af8b4d5dc7e1c93430d75759419af19f8819f7161f0570470e96507fc18d483e', 'Staff', 'Lab & Network Coordinator', 1),
(3, 'EMP003', 'Mr. Manjunath Gowda', 'manjunath.g@bmsit.in', 'pbkdf2:sha256:1000000$xOQrMxuJEmokGPRa$af8b4d5dc7e1c93430d75759419af19f8819f7161f0570470e96507fc18d483e', 'Staff', 'Maintenance Officer', 4),
(4, 'EMP004', 'Mrs. Lakshmi N', 'lakshmi.n@bmsit.in', 'pbkdf2:sha256:1000000$xOQrMxuJEmokGPRa$af8b4d5dc7e1c93430d75759419af19f8819f7161f0570470e96507fc18d483e', 'Staff', 'Hostel Warden', 2),
(5, 'EMP005', 'Dr. Raghavendra Rao', 'raghavendra.r@bmsit.in', 'pbkdf2:sha256:1000000$xOQrMxuJEmokGPRa$af8b4d5dc7e1c93430d75759419af19f8819f7161f0570470e96507fc18d483e', 'Staff', 'Library & Academic In-charge', 3);

-- 4. Students (100 across 5 departments; student_id = 1 is Chaitanya Thakur)
INSERT INTO Student (student_id, usn, name, email, password_hash, phone, semester, dept_id) VALUES
(1, '1BY25CS079', 'Chaitanya Thakur', 'chaitanya.1by25cs079@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010001', 3, 1),
(2, '1TD25CS033', 'Amruth M Gaddikeri', 'amruth.1td25cs033@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010002', 3, 1),
(3, '1TD25CS186', 'Niroop Purushothama', 'niroop.1td25cs186@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010003', 3, 1),
(4, '1TD25CS179', 'Navneeth M N', 'navneeth.1td25cs179@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010004', 3, 1),
(5, '1BY25CS005', 'Aarav Sharma', 'aarav.1by25cs005@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010005', 3, 1),
(6, '1BY25CS006', 'Aditi Hegde', 'aditi.1by25cs006@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010006', 5, 1),
(7, '1BY25CS007', 'Akash Shetty', 'akash.1by25cs007@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010007', 7, 1),
(8, '1BY25CS008', 'Ananya Bhat', 'ananya.1by25cs008@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010008', 1, 1),
(9, '1BY25CS009', 'Anirudh Menon', 'anirudh.1by25cs009@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010009', 3, 1),
(10, '1BY25CS010', 'Anjali Prasad', 'anjali.1by25cs010@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010010', 5, 1),
(11, '1BY25CS011', 'Arjun Singh', 'arjun.1by25cs011@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010011', 7, 1),
(12, '1BY25CS012', 'Aryan Acharya', 'aryan.1by25cs012@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010012', 1, 1),
(13, '1BY25CS013', 'Bhavana Kamat', 'bhavana.1by25cs013@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010013', 3, 1),
(14, '1BY25CS014', 'Chetan Mishra', 'chetan.1by25cs014@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010014', 5, 1),
(15, '1BY25CS015', 'Darshan Babu', 'darshan.1by25cs015@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010015', 7, 1),
(16, '1BY25CS016', 'Deepak Kulkarni', 'deepak.1by25cs016@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010016', 1, 1),
(17, '1BY25CS017', 'Devika Deshmukh', 'devika.1by25cs017@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010017', 3, 1),
(18, '1BY25CS018', 'Dhanush Gowda', 'dhanush.1by25cs018@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010018', 5, 1),
(19, '1BY25CS019', 'Divya Joshi', 'divya.1by25cs019@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010019', 7, 1),
(20, '1BY25CS020', 'Gaurav Kamath', 'gaurav.1by25cs020@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010020', 1, 1),
(21, '1BY25IS001', 'Ananya Rao', 'ananya.1by25is001@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010021', 3, 2),
(22, '1BY25IS002', 'Harshitha Naik', 'harshitha.1by25is002@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010022', 5, 2),
(23, '1BY25IS003', 'Ishaan Desai', 'ishaan.1by25is003@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010023', 7, 2),
(24, '1BY25IS004', 'Janavi Pandey', 'janavi.1by25is004@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010024', 1, 2),
(25, '1BY25IS005', 'Karthik Kumar', 'karthik.1by25is005@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010025', 3, 2),
(26, '1BY25IS006', 'Kavya Sharma', 'kavya.1by25is006@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010026', 5, 2),
(27, '1BY25IS007', 'Keerthi Hegde', 'keerthi.1by25is007@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010027', 7, 2),
(28, '1BY25IS008', 'Kiran Shetty', 'kiran.1by25is008@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010028', 1, 2),
(29, '1BY25IS009', 'Kruthi Bhat', 'kruthi.1by25is009@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010029', 3, 2),
(30, '1BY25IS010', 'Lakshmi Menon', 'lakshmi.1by25is010@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010030', 5, 2),
(31, '1BY25IS011', 'Likith Prasad', 'likith.1by25is011@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010031', 7, 2),
(32, '1BY25IS012', 'Madhav Singh', 'madhav.1by25is012@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010032', 1, 2),
(33, '1BY25IS013', 'Manasa Acharya', 'manasa.1by25is013@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010033', 3, 2),
(34, '1BY25IS014', 'Manoj Kamat', 'manoj.1by25is014@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010034', 5, 2),
(35, '1BY25IS015', 'Meghana Mishra', 'meghana.1by25is015@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010035', 7, 2),
(36, '1BY25IS016', 'Nandini Babu', 'nandini.1by25is016@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010036', 1, 2),
(37, '1BY25IS017', 'Nikhil Kulkarni', 'nikhil.1by25is017@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010037', 3, 2),
(38, '1BY25IS018', 'Nisha Deshmukh', 'nisha.1by25is018@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010038', 5, 2),
(39, '1BY25IS019', 'Nithin Gowda', 'nithin.1by25is019@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010039', 7, 2),
(40, '1BY25IS020', 'Pallavi Joshi', 'pallavi.1by25is020@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010040', 1, 2),
(41, '1BY25EC001', 'Rohan Deshmukh', 'rohan.1by25ec001@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010041', 3, 3),
(42, '1BY25EC002', 'Pooja Verma', 'pooja.1by25ec002@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010042', 5, 3),
(43, '1BY25EC003', 'Pranav Naik', 'pranav.1by25ec003@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010043', 7, 3),
(44, '1BY25EC004', 'Prashanth Desai', 'prashanth.1by25ec004@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010044', 1, 3),
(45, '1BY25EC005', 'Preethi Pandey', 'preethi.1by25ec005@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010045', 3, 3),
(46, '1BY25EC006', 'Priya Kumar', 'priya.1by25ec006@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010046', 5, 3),
(47, '1BY25EC007', 'Rahul Sharma', 'rahul.1by25ec007@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010047', 7, 3),
(48, '1BY25EC008', 'Rakshith Hegde', 'rakshith.1by25ec008@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010048', 1, 3),
(49, '1BY25EC009', 'Ramesh Shetty', 'ramesh.1by25ec009@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010049', 3, 3),
(50, '1BY25EC010', 'Rashmi Bhat', 'rashmi.1by25ec010@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010050', 5, 3),
(51, '1BY25EC011', 'Rhea Menon', 'rhea.1by25ec011@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010051', 7, 3),
(52, '1BY25EC012', 'Rishabh Prasad', 'rishabh.1by25ec012@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010052', 1, 3),
(53, '1BY25EC013', 'Rohan Singh', 'rohan.1by25ec013@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010053', 3, 3),
(54, '1BY25EC014', 'Roshni Acharya', 'roshni.1by25ec014@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010054', 5, 3),
(55, '1BY25EC015', 'Sagar Kamat', 'sagar.1by25ec015@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010055', 7, 3),
(56, '1BY25EC016', 'Sahana Mishra', 'sahana.1by25ec016@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010056', 1, 3),
(57, '1BY25EC017', 'Sandeep Babu', 'sandeep.1by25ec017@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010057', 3, 3),
(58, '1BY25EC018', 'Sanjana Kulkarni', 'sanjana.1by25ec018@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010058', 5, 3),
(59, '1BY25EC019', 'Santhosh Deshmukh', 'santhosh.1by25ec019@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010059', 7, 3),
(60, '1BY25EC020', 'Shreya Gowda', 'shreya.1by25ec020@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010060', 1, 3),
(61, '1BY25ME001', 'Sneha Patil', 'sneha.1by25me001@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010061', 3, 4),
(62, '1BY25ME002', 'Sindhu Nayak', 'sindhu.1by25me002@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010062', 5, 4),
(63, '1BY25ME003', 'Sneha Verma', 'sneha.1by25me003@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010063', 7, 4),
(64, '1BY25ME004', 'Srinivas Naik', 'srinivas.1by25me004@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010064', 1, 4),
(65, '1BY25ME005', 'Suhas Desai', 'suhas.1by25me005@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010065', 3, 4),
(66, '1BY25ME006', 'Sumukh Pandey', 'sumukh.1by25me006@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010066', 5, 4),
(67, '1BY25ME007', 'Sushma Kumar', 'sushma.1by25me007@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010067', 7, 4),
(68, '1BY25ME008', 'Swathi Sharma', 'swathi.1by25me008@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010068', 1, 4),
(69, '1BY25ME009', 'Tanvi Hegde', 'tanvi.1by25me009@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010069', 3, 4),
(70, '1BY25ME010', 'Tarun Shetty', 'tarun.1by25me010@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010070', 5, 4),
(71, '1BY25ME011', 'Tejas Bhat', 'tejas.1by25me011@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010071', 7, 4),
(72, '1BY25ME012', 'Uday Menon', 'uday.1by25me012@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010072', 1, 4),
(73, '1BY25ME013', 'Vaishnavi Prasad', 'vaishnavi.1by25me013@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010073', 3, 4),
(74, '1BY25ME014', 'Varun Singh', 'varun.1by25me014@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010074', 5, 4),
(75, '1BY25ME015', 'Vedanth Acharya', 'vedanth.1by25me015@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010075', 7, 4),
(76, '1BY25ME016', 'Vidya Kamat', 'vidya.1by25me016@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010076', 1, 4),
(77, '1BY25ME017', 'Vignesh Mishra', 'vignesh.1by25me017@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010077', 3, 4),
(78, '1BY25ME018', 'Vikas Babu', 'vikas.1by25me018@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010078', 5, 4),
(79, '1BY25ME019', 'Vinay Kulkarni', 'vinay.1by25me019@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010079', 7, 4),
(80, '1BY25ME020', 'Vishal Deshmukh', 'vishal.1by25me020@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010080', 1, 4),
(81, '1BY25CV001', 'Karthik Nair', 'karthik.1by25cv001@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010081', 3, 5),
(82, '1BY25CV002', 'Yashwanth Reddy', 'yashwanth.1by25cv002@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010082', 5, 5),
(83, '1BY25CV003', 'Abhishek Nayak', 'abhishek.1by25cv003@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010083', 7, 5),
(84, '1BY25CV004', 'Aishwarya Verma', 'aishwarya.1by25cv004@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010084', 1, 5),
(85, '1BY25CV005', 'Bharath Naik', 'bharath.1by25cv005@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010085', 3, 5),
(86, '1BY25CV006', 'Chandan Desai', 'chandan.1by25cv006@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010086', 5, 5),
(87, '1BY25CV007', 'Deeksha Pandey', 'deeksha.1by25cv007@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010087', 7, 5),
(88, '1BY25CV008', 'Ganesh Kumar', 'ganesh.1by25cv008@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010088', 1, 5),
(89, '1BY25CV009', 'Hemanth Sharma', 'hemanth.1by25cv009@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010089', 3, 5),
(90, '1BY25CV010', 'Jeevitha Hegde', 'jeevitha.1by25cv010@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010090', 5, 5),
(91, '1BY25CV011', 'Kushal Shetty', 'kushal.1by25cv011@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010091', 7, 5),
(92, '1BY25CV012', 'Lavanya Bhat', 'lavanya.1by25cv012@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010092', 1, 5),
(93, '1BY25CV013', 'Mahesh Menon', 'mahesh.1by25cv013@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010093', 3, 5),
(94, '1BY25CV014', 'Nagaraj Prasad', 'nagaraj.1by25cv014@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010094', 5, 5),
(95, '1BY25CV015', 'Omkar Singh', 'omkar.1by25cv015@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010095', 7, 5),
(96, '1BY25CV016', 'Prajwal Acharya', 'prajwal.1by25cv016@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010096', 1, 5),
(97, '1BY25CV017', 'Ranjitha Kamat', 'ranjitha.1by25cv017@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010097', 3, 5),
(98, '1BY25CV018', 'Shashank Mishra', 'shashank.1by25cv018@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010098', 5, 5),
(99, '1BY25CV019', 'Spoorthi Babu', 'spoorthi.1by25cv019@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010099', 7, 5),
(100, '1BY25CV020', 'Vinayak Kulkarni', 'vinayak.1by25cv020@bmsit.in', 'pbkdf2:sha256:1000000$wUfz75elOLsfe9QZ$a6c095d16e22037b1cfbbd3e4961546282c7f40f63ddca06affdfad1cfcf4163', '9845010100', 1, 5);

-- 5. Complaints (10 tickets, IDs 1 to 10; Chaitanya Thakur raised #1, #2, #7, #10)
INSERT INTO Complaint (complaint_id, student_id, category_id, title, description, status, submitted_at, updated_at) VALUES
(1, 1, 5, 'Library e-journal login error',
 'IEEE portal shows access denied when opened from campus Wi-Fi.',
 'Pending', '2026-11-10 09:00:00', '2026-11-10 09:00:00'),
(2, 1, 2, 'Water purifier not working in Hostel Block B',
 'The drinking water cooler on the 2nd floor has not been working since yesterday.',
 'Pending', '2026-11-12 08:30:00', '2026-11-12 08:30:00'),
(3, 2, 4, 'Projector HDMI cable loose in Room A-304',
 'Classroom projector keeps flickering during morning lectures.',
 'Pending', '2026-11-15 10:00:00', '2026-11-15 10:00:00'),
(4, 3, 3, 'MySQL Workbench missing in CSE Lab 2',
 'Systems 14 to 18 in CSE Lab 2 do not have MySQL Workbench installed.',
 'Pending', '2026-11-18 11:00:00', '2026-11-18 11:00:00'),
(5, 21, 4, 'Seminar hall microphone static noise',
 'Wireless mic produces loud humming noise during presentations.',
 'Pending', '2026-11-20 14:00:00', '2026-11-20 14:00:00'),
(6, 81, 1, 'Surveying lab instrument calibration pending',
 'Two surveying instruments in the Civil lab need calibration before practicals.',
 'Pending', '2026-11-22 09:00:00', '2026-11-22 09:00:00'),
(7, 1, 3, 'Wi-Fi disconnects frequently in CSE Lab 3',
 'Network drops repeatedly during DBMS lab hours.',
 'Pending', '2026-12-01 09:30:00', '2026-12-01 09:30:00'),
(8, 61, 4, 'Damaged drawing tables in Mechanical Hall',
 'Three drafting tables in the drawing hall have loose hinges.',
 'Pending', '2026-12-03 11:00:00', '2026-12-03 11:00:00'),
(9, 41, 6, 'Internal marks mismatch on student portal',
 'Lab marks for Signals and Systems are not updated on the portal.',
 'Pending', '2026-12-06 15:00:00', '2026-12-06 15:00:00'),
(10, 1, 4, 'Streetlight off near Main Gate parking',
 'Light pole near two-wheeler parking has not worked for two evenings.',
 'Pending', '2026-12-08 18:00:00', '2026-12-08 18:00:00');

-- 6. Assignments (8 assigned; #9 and #10 stay Pending & unassigned)
INSERT INTO Assignment (complaint_id, staff_id, assigned_by, assigned_at, remarks) VALUES
(1, 5, 1, '2026-11-10 09:45:00', 'Check library proxy settings.'),
(2, 4, 1, '2026-11-12 09:15:00', 'Arrange RO filter service today.'),
(3, 3, 1, '2026-11-15 10:30:00', 'Replace HDMI cable in A-304.'),
(4, 2, 1, '2026-11-18 11:30:00', 'Install MySQL Workbench on Lab 2 PCs.'),
(5, 3, 1, '2026-11-20 14:30:00', 'Check wireless receiver and mixer.'),
(6, 5, 1, '2026-11-22 09:45:00', 'Coordinate calibration with lab technician.'),
(7, 2, 1, '2026-12-01 10:15:00', 'Inspect Lab 3 router and switch port.'),
(8, 3, 1, '2026-12-03 12:00:00', 'Send carpenter to fix hinges.');

UPDATE Complaint SET status = 'In Progress', updated_at = '2026-12-04 09:30:00' WHERE complaint_id = 8;

-- 7. Resolutions (#1 to #6)
INSERT INTO Resolution (complaint_id, staff_id, resolution_notes, resolved_at) VALUES
(1, 5, 'Updated student Wi-Fi IP range in library proxy; IEEE access verified.', '2026-11-10 15:00:00'),
(2, 4, 'Replaced RO filter cartridge and cleaned dispenser tank.', '2026-11-12 18:30:00'),
(3, 3, 'Replaced faulty HDMI cable and tested projector display.', '2026-11-15 18:00:00'),
(4, 2, 'Installed MySQL Workbench 8.0 on systems 14 to 18.', '2026-11-18 16:00:00'),
(5, 3, 'Replaced receiver antenna and adjusted mic frequency.', '2026-11-21 02:00:00'),
(6, 5, 'Completed calibration of both surveying instruments.', '2026-11-22 18:00:00');

-- 8. Complaint_Support (Likes & Resolution Confirmations for 70% close rule)
--   #1 (Resolved): 10 likes, 8 confirmed (80% -> Ready to Close)
--   #2 (Resolved): 10 likes, 6 confirmed (60% -> Blocked; Chaitanya #1 has not confirmed yet!)
--   #3 (Closed)  : 5 likes,  4 confirmed (80% -> Valid Closed)
--   #4 (Resolved): 10 likes, 4 confirmed (40% -> Blocked from closing)
--   #5 (Resolved): 5 likes,  4 confirmed (80% -> Ready to Close)
--   #6 (Closed)  : 4 likes,  3 confirmed (75% -> Valid Closed)
--   #7..#10 (Open): supported by students, 0 confirmed
INSERT INTO Complaint_Support (complaint_id, student_id, liked_at, confirmed_resolved, confirmed_at) VALUES
(1, 1, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 2, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 3, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 4, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 5, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 6, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 7, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 8, '2026-11-10 09:30:00', 1, '2026-11-10 17:00:00'),
(1, 9, '2026-11-10 09:30:00', 0, NULL),
(1, 10, '2026-11-10 09:30:00', 0, NULL),
(2, 1, '2026-11-12 09:00:00', 0, NULL),
(2, 2, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 3, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 4, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 5, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 6, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 7, '2026-11-12 09:00:00', 1, '2026-11-12 20:00:00'),
(2, 8, '2026-11-12 09:00:00', 0, NULL),
(2, 9, '2026-11-12 09:00:00', 0, NULL),
(2, 10, '2026-11-12 09:00:00', 0, NULL),
(3, 1, '2026-11-15 10:15:00', 1, '2026-11-15 19:30:00'),
(3, 2, '2026-11-15 10:15:00', 1, '2026-11-15 19:30:00'),
(3, 3, '2026-11-15 10:15:00', 1, '2026-11-15 19:30:00'),
(3, 4, '2026-11-15 10:15:00', 1, '2026-11-15 19:30:00'),
(3, 5, '2026-11-15 10:15:00', 0, NULL),
(4, 1, '2026-11-18 11:20:00', 0, NULL),
(4, 2, '2026-11-18 11:20:00', 0, NULL),
(4, 3, '2026-11-18 11:20:00', 1, '2026-11-18 18:00:00'),
(4, 4, '2026-11-18 11:20:00', 1, '2026-11-18 18:00:00'),
(4, 5, '2026-11-18 11:20:00', 1, '2026-11-18 18:00:00'),
(4, 6, '2026-11-18 11:20:00', 1, '2026-11-18 18:00:00'),
(4, 7, '2026-11-18 11:20:00', 0, NULL),
(4, 8, '2026-11-18 11:20:00', 0, NULL),
(4, 9, '2026-11-18 11:20:00', 0, NULL),
(4, 10, '2026-11-18 11:20:00', 0, NULL),
(5, 21, '2026-11-20 14:20:00', 1, '2026-11-21 09:30:00'),
(5, 22, '2026-11-20 14:20:00', 1, '2026-11-21 09:30:00'),
(5, 23, '2026-11-20 14:20:00', 1, '2026-11-21 09:30:00'),
(5, 24, '2026-11-20 14:20:00', 1, '2026-11-21 09:30:00'),
(5, 25, '2026-11-20 14:20:00', 0, NULL),
(6, 81, '2026-11-22 09:30:00', 1, '2026-11-22 19:00:00'),
(6, 82, '2026-11-22 09:30:00', 1, '2026-11-22 19:00:00'),
(6, 83, '2026-11-22 09:30:00', 1, '2026-11-22 19:00:00'),
(6, 84, '2026-11-22 09:30:00', 0, NULL),
(7, 1, '2026-12-01 10:00:00', 0, NULL),
(7, 2, '2026-12-01 10:00:00', 0, NULL),
(7, 3, '2026-12-01 10:00:00', 0, NULL),
(7, 4, '2026-12-01 10:00:00', 0, NULL),
(7, 5, '2026-12-01 10:00:00', 0, NULL),
(7, 6, '2026-12-01 10:00:00', 0, NULL),
(7, 7, '2026-12-01 10:00:00', 0, NULL),
(7, 8, '2026-12-01 10:00:00', 0, NULL),
(8, 61, '2026-12-03 11:30:00', 0, NULL),
(8, 62, '2026-12-03 11:30:00', 0, NULL),
(8, 63, '2026-12-03 11:30:00', 0, NULL),
(8, 64, '2026-12-03 11:30:00', 0, NULL),
(8, 65, '2026-12-03 11:30:00', 0, NULL),
(8, 66, '2026-12-03 11:30:00', 0, NULL),
(9, 41, '2026-12-06 15:30:00', 0, NULL),
(9, 42, '2026-12-06 15:30:00', 0, NULL),
(9, 43, '2026-12-06 15:30:00', 0, NULL),
(9, 44, '2026-12-06 15:30:00', 0, NULL),
(9, 45, '2026-12-06 15:30:00', 0, NULL),
(9, 46, '2026-12-06 15:30:00', 0, NULL),
(9, 47, '2026-12-06 15:30:00', 0, NULL),
(10, 1, '2026-12-08 18:15:00', 0, NULL),
(10, 2, '2026-12-08 18:15:00', 0, NULL),
(10, 3, '2026-12-08 18:15:00', 0, NULL),
(10, 4, '2026-12-08 18:15:00', 0, NULL),
(10, 5, '2026-12-08 18:15:00', 0, NULL);

-- Close tickets #3 (80%) and #6 (75%) — verified by trg_prevent_premature_close!
UPDATE Complaint SET status = 'Closed', updated_at = '2026-11-16 09:00:00' WHERE complaint_id = 3;
UPDATE Complaint SET status = 'Closed', updated_at = '2026-11-23 10:00:00' WHERE complaint_id = 6;

-- 9. Feedback (ticket #2 left unrated for Chaitanya Thakur to submit feedback)
INSERT INTO Feedback (complaint_id, student_id, rating, comments, submitted_at) VALUES
(1, 1, 5, 'Fixed quickly, e-journals open fine now.', '2026-11-10 17:30:00'),
(3, 2, 4, 'Projector works properly now.', '2026-11-15 19:00:00'),
(4, 3, 5, 'All lab PCs have MySQL Workbench ready.', '2026-11-18 18:00:00'),
(5, 21, 4, 'Audio is clear now.', '2026-11-21 10:00:00'),
(6, 81, 5, 'Done on time before practicals.', '2026-11-22 19:30:00');
