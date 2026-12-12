-- ============================================================
-- Smart Campus 
-- ============================================================

CREATE DATABASE IF NOT EXISTS smart_campus
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE smart_campus;


-- ============================================================
-- Table 1: seat configuration (seat_config)
-- Stores seat details and camera coordinates
-- ============================================================
CREATE TABLE seat_config (
    seat_id       VARCHAR(20)  NOT NULL            COMMENT 'Seat ID, for example F3-A12 (floor 3, area A, seat 12)',
    floor         TINYINT      NOT NULL            COMMENT 'Floor, 1 through 5',
    zone          VARCHAR(10)  NOT NULL            COMMENT 'Area code, for example A, B, or C',
    camera_id     VARCHAR(20)  NOT NULL            COMMENT 'Camera ID for the seat',
    roi_x1        SMALLINT     NOT NULL            COMMENT 'Top-left x coordinate in pixels',
    roi_y1        SMALLINT     NOT NULL            COMMENT 'Top-left y coordinate in pixels',
    roi_x2        SMALLINT     NOT NULL            COMMENT 'Bottom-right x coordinate in pixels',
    roi_y2        SMALLINT     NOT NULL            COMMENT 'Bottom-right y coordinate in pixels',
    is_active     TINYINT(1)   NOT NULL DEFAULT 1  COMMENT 'Seat availability: 1 = active, 0 = closed or under maintenance',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Record creation timestamp',

    PRIMARY KEY (seat_id),
    INDEX idx_floor      (floor),
    INDEX idx_floor_zone (floor, zone),
    INDEX idx_camera     (camera_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Stable seat configuration, including camera ROI coordinates';


-- ============================================================
-- Table 2: seat status history (seat_status_log)
-- Stores the detections from each inference pass
-- Reads use Redis; this table archives history and supports investigations
-- ============================================================
CREATE TABLE seat_status_log (
    id                 BIGINT       NOT NULL AUTO_INCREMENT  COMMENT 'Auto-incrementing primary key',
    seat_id            VARCHAR(20)  NOT NULL                 COMMENT 'Seat ID (seat_config.seat_id)',
    floor              TINYINT      NOT NULL                 COMMENT 'Floor (denormalized to support aggregation)',
    zone               VARCHAR(10)  NOT NULL                 COMMENT 'Area (denormalized)',
    detected_at        DATETIME     NOT NULL                 COMMENT 'Detection timestamp from the camera frame',
    has_person         TINYINT(1)   NOT NULL DEFAULT 0       COMMENT 'YOLO detected a person: 1 = yes, 0 = no',
    has_object         TINYINT(1)   NOT NULL DEFAULT 0       COMMENT 'YOLO detected an object such as a bag, laptop, or book: 1 = yes, 0 = no',
    status             VARCHAR(20)  NOT NULL                 COMMENT 'Seat state: free, occupied, suspected (held), or unavailable',
    suspect_duration   SMALLINT     NOT NULL DEFAULT 0       COMMENT 'Minutes suspected of being held. Reset when a person appears; accumulate for object-only detections',

    PRIMARY KEY (id),
    INDEX idx_seat_time   (seat_id, detected_at),   -- Look up a seat''s state history
    INDEX idx_time        (detected_at),             -- Query a time range
    INDEX idx_floor_time  (floor, detected_at),      -- Aggregate by floor
    INDEX idx_status      (status, detected_at)      -- Find seats suspected of being held
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Historical seat status, written every 30 minutes; reads are served from Redis';


-- ============================================================
-- Table 3: gate traffic (gate_log)
-- Tracks entries and exits to calculate the current occupancy
-- Also serves as training input for XGBoost attendance forecasts
-- ============================================================
CREATE TABLE gate_log (
    id               INT         NOT NULL AUTO_INCREMENT  COMMENT 'Auto-incrementing primary key',
    recorded_at      DATETIME    NOT NULL                 COMMENT 'Timestamp for a five- or ten-minute aggregation',
    enter_count      SMALLINT    NOT NULL DEFAULT 0       COMMENT 'Entries during the interval',
    exit_count       SMALLINT    NOT NULL DEFAULT 0       COMMENT 'Exits during the interval',
    total_in_library SMALLINT    NOT NULL DEFAULT 0       COMMENT 'Current attendance: previous count plus entries minus exits',
    capacity         SMALLINT    NOT NULL DEFAULT 2000    COMMENT 'Total seat capacity, displayed as total_in_library/capacity',
    crowding_level   VARCHAR(10) NOT NULL                 COMMENT 'Crowding level: low, medium, high or full (capacity warning)',
    is_exam_week     TINYINT(1)  NOT NULL DEFAULT 0       COMMENT 'Exam-week flag for forecasting: 1 = yes, 0 = no',
    day_of_week      TINYINT     NOT NULL                 COMMENT 'Day of week for forecasting: 1 = Monday, 7 = Sunday',
    hour_of_day      TINYINT     NOT NULL                 COMMENT 'Hour for forecasting (0 through 23)',

    PRIMARY KEY (id),
    UNIQUE INDEX idx_recorded_at (recorded_at),    -- One record per timestamp
    INDEX idx_exam_week_time (is_exam_week, recorded_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Gate traffic for crowding displays and training the XGBoost forecaster';


-- ============================================================
-- Table 4: user accounts (users)
-- Stores accounts for students, administrators, and school managers
-- ============================================================
CREATE TABLE users (
    id            INT          NOT NULL AUTO_INCREMENT  COMMENT 'Auto-incrementing primary key',
    student_id    VARCHAR(20)  NOT NULL                 COMMENT 'Unique student or employee ID',
    name          VARCHAR(50)  NOT NULL                 COMMENT 'Name',
    role          VARCHAR(20)  NOT NULL DEFAULT 'student' COMMENT 'Role: student, admin, or school manager',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Account creation timestamp',
    last_login_at DATETIME                              COMMENT 'Last sign-in timestamp',

    PRIMARY KEY (id),
    UNIQUE INDEX idx_student_id (student_id),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Accounts for students, administrators, and school managers';


-- ============================================================
-- Table 5: appeals (appeal)
-- Students can dispute false alarms or report seat holding
-- Records the result after an administrator acts
-- ============================================================
CREATE TABLE appeal (
    id            INT          NOT NULL AUTO_INCREMENT  COMMENT 'Auto-incrementing primary key',
    seat_id       VARCHAR(20)  NOT NULL                 COMMENT 'Seat ID concerned',
    submitted_by  INT          NOT NULL                 COMMENT 'ID of the user filing the appeal (users.id)',
    submitted_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Submission timestamp',
    issue_type    VARCHAR(30)  NOT NULL                 COMMENT 'Issue: false_alarm = dispute; real_squatter = seat-holding report; other = other',
    description   TEXT                                  COMMENT 'Appeal details entered by the student',
    status        VARCHAR(20)  NOT NULL DEFAULT 'pending' COMMENT 'Appeal status: pending, processing, or resolved',
    result        VARCHAR(30)                           COMMENT 'Resolution: confirmed = seat released; normal_use = normal use; false_alarm = corrected; no_action = deferred',
    handled_by    INT                                   COMMENT 'ID of the administrator handling the appeal (users.id)',
    handled_at    DATETIME                              COMMENT 'Resolution timestamp',

    PRIMARY KEY (id),
    INDEX idx_seat_id    (seat_id),
    INDEX idx_status     (status),
    INDEX idx_submitted  (submitted_at),
    INDEX idx_handled_by (handled_by)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Student appeals and seat-holding reports, with administrator resolutions';


-- ============================================================
-- Table 6: administrator actions (admin_action_log)
-- Records each administrator action on a seat suspected of being held
--  Use records to refine detection rules and reduce false alarms
-- ============================================================
CREATE TABLE admin_action_log (
    id           INT          NOT NULL AUTO_INCREMENT  COMMENT 'Auto-incrementing primary key',
    seat_id      VARCHAR(20)  NOT NULL                 COMMENT 'Seat ID for the action',
    action       VARCHAR(30)  NOT NULL                 COMMENT 'Action: release = free seat; keep = normal use; hold = defer; false_alarm = incorrect detection',
    admin_id     INT          NOT NULL                 COMMENT 'ID of the acting administrator (users.id)',
    note         VARCHAR(200)                          COMMENT 'Optional administrator note',
    acted_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Action timestamp',
    suspect_min_at_action SMALLINT NOT NULL DEFAULT 0  COMMENT 'Minutes suspected of being held at the time of the action, used to evaluate the rule',

    PRIMARY KEY (id),
    INDEX idx_seat_id  (seat_id),
    INDEX idx_admin    (admin_id),
    INDEX idx_acted_at (acted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
  COMMENT='Administrator action history for auditing and improving the occupancy rule';


-- ============================================================
-- Sample data for local tests
-- ============================================================

-- Sample configuration for the first four seats in floor 3, area A
INSERT INTO seat_config (seat_id, floor, zone, camera_id, roi_x1, roi_y1, roi_x2, roi_y2) VALUES
('F3-A01', 3, 'A', 'CAM-3A', 120, 80,  280, 200),
('F3-A02', 3, 'A', 'CAM-3A', 290, 80,  450, 200),
('F3-A03', 3, 'A', 'CAM-3A', 120, 210, 280, 330),
('F3-A04', 3, 'A', 'CAM-3A', 290, 210, 450, 330);

-- Sample user accounts
INSERT INTO users (student_id, name, role) VALUES
('2021001001', 'Student Zhang',   'student'),
('2021001002', 'Student Li',   'student'),
('LIB-ADMIN1', 'Administrator Wang', 'admin'),
('SCHOOL-MGR', 'Library Director', 'manager');

-- Sample gate data showing a simulated rise in weekday occupancy
INSERT INTO gate_log (recorded_at, enter_count, exit_count, total_in_library, capacity, crowding_level, is_exam_week, day_of_week, hour_of_day) VALUES
('2025-06-16 08:00:00',  15,  2,   13, 2000, 'low',    0, 1, 8),
('2025-06-16 08:30:00',  42,  5,   50, 2000, 'low',    0, 1, 8),
('2025-06-16 09:00:00',  88, 12,  126, 2000, 'low',    0, 1, 9),
('2025-06-16 19:00:00', 210, 45,  680, 2000, 'high',   0, 1, 19),
('2025-06-16 20:00:00', 120, 90,  710, 2000, 'high',   0, 1, 20),
('2025-06-16 21:30:00',  30, 180, 412, 2000, 'medium', 0, 1, 21);

-- Sample seat states (F3-A01 has been flagged for 22 minutes)
INSERT INTO seat_status_log (seat_id, floor, zone, detected_at, has_person, has_object, status, suspect_duration) VALUES
('F3-A01', 3, 'A', '2025-06-16 20:00:00', 0, 1, 'suspected', 22),
('F3-A02', 3, 'A', '2025-06-16 20:00:00', 1, 1, 'occupied',   0),
('F3-A03', 3, 'A', '2025-06-16 20:00:00', 0, 0, 'free',        0),
('F3-A04', 3, 'A', '2025-06-16 20:00:00', 0, 1, 'suspected',   8);

-- Sample appeal for a false alarm at F3-A01
INSERT INTO appeal (seat_id, submitted_by, issue_type, description, status) VALUES
('F3-A01', 1, 'false_alarm', 'This is my seat. I stepped away to print a document and left my bag there.', 'pending');
