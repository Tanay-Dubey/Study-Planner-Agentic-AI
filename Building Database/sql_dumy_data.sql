CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_name VARCHAR(100),
    abbreviation VARCHAR(100),
    type VARCHAR(100)
);

CREATE TABLE course_enrollment (
    course_name TEXT,
    abbreviation TEXT PRIMARY KEY,
    no_of_enrolled_students INT,
    no_of_registered_students INT
);

CREATE TABLE course_metrics (
    course_name TEXT,
    abbreviation TEXT PRIMARY KEY,
    pass_rate NUMERIC(5,2),
    fail_rate NUMERIC(5,2),
    average_grade NUMERIC(3,2),
    median_grade NUMERIC(3,2),
    mode_grade NUMERIC(3,2),
    standard_deviation NUMERIC(3,2),
    first_attempt_pass_rate NUMERIC(5,2),
    percentile_25 NUMERIC(3,2),
    percentile_75 NUMERIC(3,2)
);

CREATE TABLE course_availability (
    course_name TEXT,
    abbreviation TEXT PRIMARY KEY,
    taught_in_semester TEXT,
    exam_in_semester TEXT
);

INSERT INTO courses (course_name, abbreviation, type) VALUES
('Deep Learning', 'DPLE', 'Master'),
('Computer Vision and AI', 'CVAE', 'Master'),
('Autonomous Robots', 'AURE', 'Master'),
('Machine Learning', 'MALE', 'Master'),
('Modern Databases and NoSQL', 'MDNE', 'Master'),
('NLP and Information Retrieval', 'NLPE', 'Master'),
('AI Project', 'AIPR', 'Master'),
('Interdisciplinary Topic', 'INTP', 'Master'),
('AI Conference', 'AICO', 'Master');

INSERT INTO courses (course_name, abbreviation, type) VALUES
('Industrie 4.0 Project', '140P', 'Bridge'),
('International Affairs & Intercultural Meeting', 'INT', 'Bridge'),
('Robotics Starter', 'ROS', 'Bridge'),
('Programmieren für KI 1', 'PK1', 'Bridge'),
('Medical Systems Engineering', 'MSE', 'Bridge'),
('Intercultural Competence', 'IC', 'Bridge'),
('Software Project', 'SWP', 'Bridge'),
('Programming Starter', 'PRS', 'Bridge'),
('Business Model Innovation', 'SEM2', 'Bridge'),
('Web-Technologies', 'WEB', 'Bridge');

INSERT INTO course_enrollment VALUES
('Deep Learning', 'DPLE', 85, 60),
('Computer Vision and AI', 'CVAE', 80, 55),
('Autonomous Robots', 'AURE', 75, 65),
('Machine Learning', 'MALE', 90, 85),
('Modern Databases and NoSQL', 'MDNE', 95, 92),
('NLP and Information Retrieval', 'NLPE', 70, 55),
('AI Project', 'AIPR', 88, 85),
('Interdisciplinary Topic', 'INTP', 98, 97),
('AI Conference', 'AICO', 96, 95),
('Industrie 4.0 Project', '140P', 60, 55),
('International Affairs & Intercultural Meeting', 'INT', 65, 63),
('Robotics Starter', 'ROS', 70, 68),
('Programmieren für KI 1', 'PK1', 80, 50),
('Medical Systems Engineering', 'MSE', 75, 65),
('Intercultural Competence', 'IC', 85, 83),
('Software Project', 'SWP', 78, 75),
('Programming Starter', 'PRS', 82, 48),
('Business Model Innovation', 'SEM2', 90, 88),
('Web-Technologies', 'WEB', 88, 80);

INSERT INTO course_metrics VALUES
('Deep Learning', 'DPLE', 35.00, 65.00, 3.9, 4.0, 4.0, 0.60, 30.00, 3.7, 4.5),
('Computer Vision and AI', 'CVAE', 40.00, 60.00, 3.7, 3.7, 4.0, 0.55, 35.00, 3.5, 4.3),
('Autonomous Robots', 'AURE', 70.00, 30.00, 2.8, 2.7, 2.3, 0.50, 65.00, 2.3, 3.2),
('Machine Learning', 'MALE', 68.00, 32.00, 2.9, 3.0, 3.0, 0.45, 62.00, 2.5, 3.3),
('Modern Databases and NoSQL', 'MDNE', 90.00, 10.00, 2.0, 2.0, 1.7, 0.35, 88.00, 1.7, 2.3),
('NLP and Information Retrieval', 'NLPE', 50.00, 50.00, 3.4, 3.3, 3.7, 0.55, 45.00, 3.0, 4.0),
('AI Project', 'AIPR', 88.00, 12.00, 2.2, 2.0, 2.0, 0.40, 85.00, 1.7, 2.7),
('Interdisciplinary Topic', 'INTP', 96.00, 4.00, 1.6, 1.7, 1.3, 0.30, 95.00, 1.3, 2.0),
('AI Conference', 'AICO', 97.00, 3.00, 1.5, 1.3, 1.3, 0.25, 96.00, 1.3, 1.7),
('Industrie 4.0 Project', '140P', 72.00, 28.00, 2.8, 3.0, 3.0, 0.50, 68.00, 2.3, 3.3),
('International Affairs & Intercultural Meeting', 'INT', 92.00, 8.00, 1.9, 2.0, 2.0, 0.30, 90.00, 1.7, 2.3),
('Robotics Starter', 'ROS', 90.00, 10.00, 2.1, 2.0, 2.0, 0.35, 88.00, 1.7, 2.5),
('Programmieren für KI 1', 'PK1', 30.00, 70.00, 4.1, 4.0, 5.0, 0.70, 25.00, 3.8, 4.7),
('Medical Systems Engineering', 'MSE', 60.00, 40.00, 3.5, 3.3, 3.7, 0.60, 55.00, 3.0, 4.0),
('Intercultural Competence', 'IC', 94.00, 6.00, 1.8, 2.0, 2.0, 0.25, 93.00, 1.7, 2.0),
('Software Project', 'SWP', 91.00, 9.00, 2.0, 2.0, 2.0, 0.30, 89.00, 1.7, 2.3),
('Programming Starter', 'PRS', 28.00, 72.00, 4.2, 4.3, 5.0, 0.75, 22.00, 4.0, 4.8),
('Business Model Innovation', 'SEM2', 93.00, 7.00, 1.9, 2.0, 2.0, 0.30, 91.00, 1.7, 2.3),
('Web-Technologies', 'WEB', 65.00, 35.00, 3.1, 3.0, 3.0, 0.50, 60.00, 2.7, 3.7);


INSERT INTO course_availability VALUES
('Deep Learning', 'DPLE', 'Summer, Winter', 'Summer, Winter'),
('Computer Vision and AI', 'CVAE', 'Summer', 'Summer, Winter'),
('Autonomous Robots', 'AURE', 'Summer', 'Summer, Winter'),
('Machine Learning', 'MALE', 'Winter', 'Winter'),
('Modern Databases and NoSQL', 'MDNE', 'Winter', 'Winter'),
('NLP and Information Retrieval', 'NLPE', 'Winter', 'Winter'),
('AI Project', 'AIPR', 'Winter', 'Winter'),
('Interdisciplinary Topic', 'INTP', 'Winter', 'Winter'),
('AI Conference', 'AICO', 'Summer', 'Summer'),
('Industrie 4.0 Project', '140P', 'Summer, Winter', 'Summer, Winter'),
('International Affairs & Intercultural Meeting', 'INT', 'Summer', 'Summer'),
('Robotics Starter', 'ROS', 'Summer', 'Summer'),
('Programmieren für KI 1', 'PK1', 'Winter', 'Winter'),
('Medical Systems Engineering', 'MSE', 'Summer, Winter', 'Summer, Winter'),
('Intercultural Competence', 'IC', 'Winter', 'Winter'),
('Software Project', 'SWP', 'Winter', 'Winter'),
('Programming Starter', 'PRS', 'Summer', 'Summer'),
('Business Model Innovation', 'SEM2', 'Winter', 'Winter'),
('Web-Technologies', 'WEB', 'Summer', 'Summer');


INSERT INTO courses (course_name, abbreviation, type) VALUES
('Advanced Deep Learning', 'ADL', 'Elective'),
('Selected Topics of Artificial Intelligence', 'AMKI', 'Elective'),
('Deep Reinforcement Learning', 'DRL', 'Elective'),
('Energy Management with AI Methods', 'EMAI', 'Elective'),
('AI Security and Privacy', 'AISP', 'Elective'),
('Embedded Intelligence', 'EMBI', 'Elective'),
('Symbolic AI and Rule Based Agents', 'SARA', 'Elective');


INSERT INTO course_enrollment VALUES
('Advanced Deep Learning', 'ADL', 25, 18),
('Selected Topics of Artificial Intelligence', 'AMKI', 22, 15),
('Deep Reinforcement Learning', 'DRL', 70, 58),
('Energy Management with AI Methods', 'EMAI', 85, 80),
('AI Security and Privacy', 'AISP', 15, 10),
('Embedded Intelligence', 'EMBI', 95, 92),
('Symbolic AI and Rule Based Agents', 'SARA', 40, 35);


INSERT INTO course_metrics VALUES
('Advanced Deep Learning', 'ADL', 92.00, 8.00, 2.9, 3.0, 3.0, 0.45, 88.00, 2.5, 3.4),
('Selected Topics of Artificial Intelligence', 'AMKI', 55.00, 45.00, 3.6, 3.5, 3.7, 0.60, 50.00, 3.2, 4.2),
('Deep Reinforcement Learning', 'DRL', 82.00, 18.00, 2.6, 2.7, 2.3, 0.50, 78.00, 2.2, 3.1),
('Energy Management with AI Methods', 'EMAI', 95.00, 5.00, 1.8, 2.0, 2.0, 0.30, 93.00, 1.5, 2.2),
('AI Security and Privacy', 'AISP', 25.00, 75.00, 4.2, 4.3, 5.0, 0.70, 20.00, 3.9, 4.8),
('Embedded Intelligence', 'EMBI', 97.00, 3.00, 1.6, 1.7, 1.3, 0.25, 95.00, 1.3, 2.0),
('Symbolic AI and Rule Based Agents', 'SARA', 68.00, 32.00, 3.1, 3.0, 3.0, 0.55, 65.00, 2.7, 3.6);


INSERT INTO course_availability VALUES
('Advanced Deep Learning', 'ADL', 'Summer, Winter', 'Summer, Winter'),
('Selected Topics of Artificial Intelligence', 'AMKI', 'Winter', 'Winter'),
('Deep Reinforcement Learning', 'DRL', 'Summer, Winter', 'Summer, Winter'),
('Energy Management with AI Methods', 'EMAI', 'Winter', 'Winter'),
('AI Security and Privacy', 'AISP', 'Summer', 'Summer'),
('Embedded Intelligence', 'EMBI', 'Summer', 'Summer'),
('Symbolic AI and Rule Based Agents', 'SARA', 'Summer', 'Summer');

select * from courses;