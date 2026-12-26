CREATE DATABASE IF NOT EXISTS saathi CHARACTER SET utf8mb4;
USE saathi;
CREATE TABLE helplines(id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL UNIQUE,
  phone VARCHAR(30) NOT NULL, info VARCHAR(200) NOT NULL, verified_on DATE NOT NULL);
CREATE TABLE moods(id INT AUTO_INCREMENT PRIMARY KEY,
  mood ENUM('Good','Okay','Low','Very low') NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
INSERT INTO helplines(name,phone,info,verified_on) VALUES
('Emergency (police, ambulance)','112','All emergencies','2026-12-24'),
('Tele-MANAS (Government of India)','14416','Free mental health support. Also 1800-891-4416','2026-12-24'),
('Vandrevala Foundation','+91 9999 666 555','Free, 24x7, call or WhatsApp','2026-12-24'),
('iCall (TISS)','9152987821','Mon-Sat 10am-8pm. Call charges apply','2026-12-24'),
('SAHAI, Bengaluru','080-25497777','10am-5:30pm, closed public holidays','2026-12-24'),
('Women Helpline','181','Women facing distress or violence, 24x7','2026-12-24'),
('Childline','1098','Children needing help, 24x7','2026-12-24');
