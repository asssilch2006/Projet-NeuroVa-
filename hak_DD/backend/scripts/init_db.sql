CREATE DATABASE IF NOT EXISTS hackathon CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hackathon;

CREATE TABLE IF NOT EXISTS doctors (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  specialty VARCHAR(120),
  password_hash VARCHAR(255) NOT NULL,
  is_active_account BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patients (
  id INT AUTO_INCREMENT PRIMARY KEY,
  first_name VARCHAR(120) NOT NULL,
  last_name VARCHAR(120) NOT NULL,
  birth_date DATE NULL,
  sex VARCHAR(20) NULL,
  phone VARCHAR(40) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medical_folders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  title VARCHAR(200) NOT NULL,
  diagnosis_context TEXT NULL,
  status ENUM('new','in_progress','follow_up','closed') NOT NULL DEFAULT 'new',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_folder_patient FOREIGN KEY (patient_id) REFERENCES patients(id),
  CONSTRAINT fk_folder_doctor FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS exams (
  id INT AUTO_INCREMENT PRIMARY KEY,
  folder_id INT NOT NULL,
  modality ENUM('mri','ultrasound','retina_fundus') NOT NULL,
  uploaded_file_path VARCHAR(500) NOT NULL,
  uploaded_files JSON NULL,
  exam_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_exam_folder FOREIGN KEY (folder_id) REFERENCES medical_folders(id)
);

CREATE TABLE IF NOT EXISTS inference_jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  exam_id INT NOT NULL,
  model_type ENUM('brain_3d','diabetic_retinopathy') NOT NULL,
  approach VARCHAR(120) NULL,
  task_id VARCHAR(120) NULL,
  status ENUM('queued','running','done','failed') NOT NULL DEFAULT 'queued',
  progress INT NOT NULL DEFAULT 0,
  error_message TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  started_at DATETIME NULL,
  finished_at DATETIME NULL,
  CONSTRAINT fk_job_exam FOREIGN KEY (exam_id) REFERENCES exams(id)
);

CREATE TABLE IF NOT EXISTS inference_results (
  id INT AUTO_INCREMENT PRIMARY KEY,
  job_id INT NOT NULL UNIQUE,
  report_json JSON NULL,
  report_path VARCHAR(500) NULL,
  mask_path VARCHAR(500) NULL,
  axial_overlay_path VARCHAR(500) NULL,
  coronal_overlay_path VARCHAR(500) NULL,
  sagittal_overlay_path VARCHAR(500) NULL,
  html_3d_path VARCHAR(500) NULL,
  diagnosis_label VARCHAR(200) NULL,
  confidence FLOAT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_result_job FOREIGN KEY (job_id) REFERENCES inference_jobs(id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  event_type VARCHAR(100) NOT NULL,
  doctor_id INT NULL,
  resource_type VARCHAR(100) NULL,
  resource_id VARCHAR(120) NULL,
  details JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_doctor FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

