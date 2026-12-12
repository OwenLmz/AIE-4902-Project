USE smart_campus;

ALTER TABLE gate_log
    ADD COLUMN capacity SMALLINT NOT NULL DEFAULT 220
    COMMENT 'Total library capacity shown with the current occupancy'
    AFTER total_in_library;
