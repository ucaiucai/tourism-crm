CREATE DATABASE IF NOT EXISTS tourism_crm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tourism_crm;
SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS roles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  code VARCHAR(50) NOT NULL UNIQUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scenic_spots (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  city VARCHAR(50) NULL,
  address VARCHAR(255) NULL,
  contact_person VARCHAR(50) NULL,
  contact_phone VARCHAR(20) NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'enabled',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  real_name VARCHAR(50) NOT NULL,
  phone VARCHAR(20) NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'enabled',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_roles (
  user_id INT NOT NULL,
  role_id INT NOT NULL,
  PRIMARY KEY (user_id, role_id),
  CONSTRAINT fk_user_roles_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_user_roles_role FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS service_bookings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_no VARCHAR(32) NOT NULL UNIQUE,
  scenic_spot_id INT NOT NULL,
  travel_date DATE NOT NULL,
  ticket_status VARCHAR(20) NOT NULL DEFAULT 'pending',
  processing_status VARCHAR(20) NOT NULL DEFAULT 'new',
  owner_user_id INT NOT NULL,
  created_by_user_id INT NULL,
  source_channel VARCHAR(50) NOT NULL DEFAULT 'manual',
  remark TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_bookings_travel_date (travel_date),
  INDEX idx_bookings_owner (owner_user_id),
  INDEX idx_bookings_created_by (created_by_user_id),
  INDEX idx_bookings_ticket_status (ticket_status),
  INDEX idx_bookings_processing_status (processing_status),
  CONSTRAINT fk_bookings_scenic_spot FOREIGN KEY (scenic_spot_id) REFERENCES scenic_spots(id),
  CONSTRAINT fk_bookings_owner FOREIGN KEY (owner_user_id) REFERENCES users(id),
  CONSTRAINT fk_bookings_created_by FOREIGN KEY (created_by_user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS booking_tourists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_id INT NOT NULL,
  name VARCHAR(50) NOT NULL,
  id_card_no VARCHAR(18) NOT NULL,
  mobile VARCHAR(20) NOT NULL,
  vehicle_no VARCHAR(20) NULL,
  ticket_status VARCHAR(20) NOT NULL DEFAULT 'pending',
  ticket_screenshots TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_tourists_booking_id (booking_id),
  INDEX idx_tourists_name (name),
  INDEX idx_tourists_mobile (mobile),
  INDEX idx_tourists_id_card_no (id_card_no),
  CONSTRAINT fk_tourists_booking FOREIGN KEY (booking_id) REFERENCES service_bookings(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS booking_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  booking_id INT NOT NULL,
  action VARCHAR(50) NOT NULL,
  old_value TEXT NULL,
  new_value TEXT NULL,
  operator_id INT NOT NULL,
  remark TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_logs_booking FOREIGN KEY (booking_id) REFERENCES service_bookings(id) ON DELETE CASCADE,
  CONSTRAINT fk_logs_operator FOREIGN KEY (operator_id) REFERENCES users(id)
);

INSERT IGNORE INTO roles (id, name, code) VALUES
  (1, '系统管理员', 'admin'),
  (2, '内勤处理', 'operator'),
  (3, '业务员', 'sales'),
  (4, '只读人员', 'viewer');

INSERT IGNORE INTO users (id, username, password_hash, real_name, phone, status) VALUES
  (1, 'admin', '$2y$10$9E7Y7jM7N9SIU53KVXtkP.JnJXP0oAkbifXm4B878CfsDcj06aSVK', '系统管理员', '13800000000', 'enabled'),
  (2, 'operator_wang', '$2y$10$9E7Y7jM7N9SIU53KVXtkP.JnJXP0oAkbifXm4B878CfsDcj06aSVK', '王俊', '13800000002', 'enabled'),
  (3, 'sales_li', '$2y$10$9E7Y7jM7N9SIU53KVXtkP.JnJXP0oAkbifXm4B878CfsDcj06aSVK', '李婷', '13800000001', 'enabled'),
  (4, 'viewer_chen', '$2y$10$9E7Y7jM7N9SIU53KVXtkP.JnJXP0oAkbifXm4B878CfsDcj06aSVK', '陈晨', '13800000003', 'enabled');

INSERT IGNORE INTO user_roles (user_id, role_id) VALUES
  (1, 1),
  (2, 2),
  (3, 3),
  (4, 4);

INSERT IGNORE INTO scenic_spots (id, name, city, address, contact_person, contact_phone, status) VALUES
  (1, '杭州西湖', '杭州', '杭州市西湖区龙井路1号', '陈经理', '0571-88888888', 'enabled'),
  (2, '千岛湖', '杭州', '淳安县千岛湖镇梦姑路', '王经理', '0571-66666666', 'enabled'),
  (3, '乌镇', '嘉兴', '桐乡市石佛南路18号', '周经理', '0573-66666666', 'enabled');

INSERT IGNORE INTO service_bookings (
  id, booking_no, scenic_spot_id, travel_date, ticket_status, processing_status, owner_user_id, created_by_user_id, source_channel, remark
) VALUES
  (1, 'BK202603060001', 1, CURDATE(), 'issued', 'done', 3, 3, 'manual', '已完成出票并短信通知游客。'),
  (2, 'BK202603060002', 2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 'pending', 'processing', 2, 2, 'manual', '待景区确认团体票。');

INSERT IGNORE INTO booking_tourists (id, booking_id, name, id_card_no, mobile, vehicle_no, ticket_status, ticket_screenshots) VALUES
  (1, 1, '张三', '330101199001011234', '13800000011', '浙A12345', 'issued', NULL),
  (2, 1, '李四', '330101199202023456', '13800000012', NULL, 'issued', NULL),
  (3, 2, '王五', '330101199303034567', '13800000013', NULL, 'pending', NULL);

INSERT IGNORE INTO booking_logs (id, booking_id, action, old_value, new_value, operator_id, remark) VALUES
  (1, 1, 'create_booking', NULL, '{\"booking_no\":\"BK202603060001\"}', 3, '初始化演示数据'),
  (2, 2, 'create_booking', NULL, '{\"booking_no\":\"BK202603060002\"}', 2, '初始化演示数据');
