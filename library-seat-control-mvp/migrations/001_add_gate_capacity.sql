USE smart_campus;

ALTER TABLE gate_log
    ADD COLUMN capacity SMALLINT NOT NULL DEFAULT 220
    COMMENT '图书馆总容量，前端展示 total_in_library/capacity'
    AFTER total_in_library;
