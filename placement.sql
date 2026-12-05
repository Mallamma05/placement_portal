CREATE DATABASE IF NOT EXISTS placement_portal;
USE placement_portal;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    usn VARCHAR(30) UNIQUE NOT NULL,
    branch VARCHAR(50),
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    job_role VARCHAR(100),
    package VARCHAR(50),
    eligibility VARCHAR(100),
    required_skills TEXT,
    deadline DATE
);

CREATE TABLE applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    company_id INT NOT NULL,
    status VARCHAR(50) DEFAULT 'Applied',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, company_id),
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (company_id) REFERENCES companies(id)
);

CREATE TABLE questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT NOT NULL,
    option1 VARCHAR(255),
    option2 VARCHAR(255),
    option3 VARCHAR(255),
    option4 VARCHAR(255),
    correct_answer INT NOT NULL,
    topic VARCHAR(50)
);

CREATE TABLE test_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    score INT NOT NULL,
    total INT NOT NULL,
    test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE preparation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    skill VARCHAR(100),
    progress INT DEFAULT 0,
    UNIQUE(student_id, skill),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample companies
INSERT INTO companies
(company_name, job_role, package, eligibility, required_skills, deadline)
VALUES
('TCS', 'Software Developer', '3.5 LPA', '60% aggregate', 'C, Python, SQL', '2027-01-15'),
('Infosys', 'System Engineer', '4 LPA', '65% aggregate', 'Java, Python, DSA', '2027-01-20'),
('Wipro', 'Project Engineer', '3.5 LPA', '60% aggregate', 'C, Java, Communication', '2027-01-25');

-- Sample aptitude questions
INSERT INTO questions
(question, option1, option2, option3, option4, correct_answer, topic)
VALUES
('What is 10 + 20?', '20', '30', '40', '50', 2, 'Aptitude'),
('What is the square of 5?', '10', '15', '20', '25', 4, 'Aptitude'),
('Which language is used for web page structure?', 'Python', 'HTML', 'C', 'Java', 2, 'Technical'),
('Which data structure follows FIFO?', 'Stack', 'Queue', 'Tree', 'Graph', 2, 'Technical'),
('What does CPU stand for?', 'Central Processing Unit', 'Computer Personal Unit', 'Control Program Unit', 'Central Process Utility', 1, 'Technical');