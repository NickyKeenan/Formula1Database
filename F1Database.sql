CREATE DATABASE IF NOT EXISTS Formula1 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE Formula1;

CREATE TABLE IF NOT EXISTS raw_staging (
	season YEAR,
    event_name VARCHAR(50),
    circuit VARCHAR(50),
    session_type VARCHAR(50),
    driver VARCHAR(50),
    driver_number INT,
    lap_number INT,
    lap_duration DECIMAL(10,3),
    compound VARCHAR(50),
    tire_age DECIMAL(10,3),
    stint_number INT
);

START TRANSACTION;
SET GLOBAL local_infile = 1;
SHOW GLOBAL variables LIKE 'local_infile';
LOAD DATA LOCAL INFILE 'C:/Users/nicho/Downloads/COS380-Final-Project-Nicholas-Keenan/Cleaned_Formula1LapData.csv'
INTO TABLE raw_staging
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' 
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;
COMMIT;
ROLLBACK;

SELECT COUNT(*) FROM raw_staging;
-- 57,585 records after import (No records lost)

SELECT
    SUM(driver IS NULL) AS missing_drivers,
    SUM(driver_number IS NULL) AS missing_driver_numbers,
    SUM(compound IS NULL) AS missing_compounds,
    SUM(lap_duration IS NULL) AS missing_lap_durations,
    SUM(tire_age IS NULL) AS missing_tire_ages,
    SUM(stint_number IS NULL) AS missing_stint_numbers
FROM raw_staging;
-- no unintended null values
SELECT
    COUNT(*) AS total_laps,
    COUNT(DISTINCT driver) AS unique_drivers,
    COUNT(DISTINCT circuit) AS unique_circuits,
    MIN(season) AS first_season,
    MAX(season) AS last_season
FROM raw_staging;
-- All records intact

-- table creation

CREATE TABLE Seasons (
	SeasonID INT AUTO_INCREMENT PRIMARY KEY,
    Season YEAR
);

CREATE TABLE Circuits (
	CircuitID INT AUTO_INCREMENT PRIMARY KEY,
    CircuitName VARCHAR(50)
);

CREATE TABLE SessionTypes (
	SessionTypeID INT AUTO_INCREMENT PRIMARY KEY,
    SessionType VARCHAR(50)
);

CREATE TABLE Drivers (
	DriverNumber INT PRIMARY KEY,
    DriverName VARCHAR(50)
);

CREATE TABLE TireCompounds (
	CompoundID INT AUTO_INCREMENT PRIMARY KEY,
    Compound VARCHAR(50)
);

CREATE TABLE Events (
	EventID INT AUTO_INCREMENT PRIMARY KEY,
    EventName VARCHAR(50),
    CircuitID INT,
    SeasonID INT,
    FOREIGN KEY (CircuitID) REFERENCES Circuits (CircuitID),
    FOREIGN KEY (SeasonID) REFERENCES seasons (seasonID)
);

CREATE TABLE Sessions (
	SessionID INT AUTO_INCREMENT PRIMARY KEY,
    SessionTypeID INT,
    EventID INT,
    FOREIGN KEY (SessionTypeID) REFERENCES SessionTypes (SessionTypeID),
    FOREIGN KEY (EventID) REFERENCES Events (EventID)
);

CREATE TABLE Stints (
    StintID INT AUTO_INCREMENT PRIMARY KEY,
    SessionID INT,
    DriverNumber INT,
    StintNumber INT,
    CompoundID INT,
    UNIQUE (SessionID, DriverNumber, StintNumber),
    FOREIGN KEY (SessionID) REFERENCES Sessions (SessionID),
    FOREIGN KEY (DriverNumber) REFERENCES Drivers (DriverNumber),
    FOREIGN KEY (CompoundID) REFERENCES TireCompounds (CompoundID)
);

CREATE TABLE Laps (
    LapID INT AUTO_INCREMENT PRIMARY KEY,
    StintID INT,
    LapNumber INT,
    LapDuration DECIMAL(10,3),
    TireAge DECIMAL(10,3),
    UNIQUE (StintID, LapNumber),
    FOREIGN KEY (StintID) REFERENCES Stints (StintID)
);

-- POPULATING TABLES

START TRANSACTION;
INSERT INTO Seasons (Season)
SELECT DISTINCT TRIM(season) 
FROM raw_staging;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Circuits (CircuitName)
SELECT DISTINCT TRIM(circuit) 
FROM raw_staging;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO SessionTypes (SessionType)
SELECT DISTINCT TRIM(session_type) 
FROM raw_staging;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Drivers (
	DriverNumber,
    DriverName
)
SELECT DISTINCT
	driver_number,
    driver
FROM raw_staging WHERE driver NOT REGEXP '^[0-9]+$';
-- manually inputting missing drivers. Had to make the insert not insert
-- values that were numbers to fix a logging issue, but there are some
-- drivers that changed their number or only participated once so their numbers
-- are not logged with their names
INSERT INTO Drivers (DriverNumber, DriverName)
VALUES
(2, 'SAR'),
(4, 'NOR'),
(7, 'DOO'),
(20, 'MAG'),
(24, 'ZHO'),
(40, 'LAW'),
(62, 'MIN');

SELECT * FROM Drivers;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO TireCompounds (Compound)
SELECT DISTINCT TRIM(compound) 
FROM raw_staging;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Events (EventName, CircuitID, SeasonID)
SELECT DISTINCT r.event_name, c.CircuitID, s.SeasonID
FROM raw_staging r
JOIN Circuits c ON c.CircuitName = r.circuit
JOIN Seasons s  ON s.Season = r.season;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Sessions (EventID, SessionTypeID)
SELECT DISTINCT e.EventID, st.SessionTypeID
FROM raw_staging r
JOIN Seasons s ON s.Season = r.season
JOIN Circuits c ON c.CircuitName = r.circuit
JOIN Events e ON e.EventName = r.event_name AND e.SeasonID  = s.SeasonID AND e.CircuitID = c.CircuitID
JOIN SessionTypes st ON st.SessionType = r.session_type;

SELECT * FROM Sessions;
COMMIT;
ROLLBACK;

-- AI generated :( the data was inputted wrong in some cases and I had no idea how to fix it
START TRANSACTION;
ALTER TABLE raw_staging ADD COLUMN stint_fixed INT;
SET SQL_SAFE_UPDATES = 0;
UPDATE raw_staging r
JOIN (
	SELECT season, event_name, session_type, driver_number, lap_number,
		SUM(is_new) OVER (
			PARTITION BY season, event_name, session_type, driver_number
			ORDER BY lap_number
		) AS stint_fixed
    FROM (
        SELECT season, event_name, session_type, driver_number, lap_number,
			CASE
				WHEN LAG(compound) OVER w IS NULL THEN 1
				WHEN compound <> LAG(compound) OVER w THEN 1
				WHEN tire_age < LAG(tire_age) OVER w THEN 1
				ELSE 0
			END AS is_new
        FROM raw_staging
        WINDOW w AS (
            PARTITION BY season, event_name, session_type, driver_number
            ORDER BY lap_number
        )
    ) a
) b
ON  b.season = r.season
AND b.event_name = r.event_name
AND b.session_type = r.session_type
AND b.driver_number = r.driver_number
AND b.lap_number = r.lap_number
SET r.stint_fixed = b.stint_fixed;
SET SQL_SAFE_UPDATES = 1;
COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Stints (SessionID, DriverNumber, StintNumber, CompoundID)
SELECT DISTINCT se.SessionID, r.driver_number, r.stint_fixed, tc.CompoundID
FROM raw_staging r
JOIN Seasons s ON s.Season = r.season
JOIN Circuits c ON c.CircuitName = r.circuit
JOIN Events e ON e.EventName = r.event_name AND e.CircuitID = c.CircuitID AND e.SeasonID  = s.SeasonID
JOIN SessionTypes st ON st.SessionType = r.session_type
JOIN Sessions se ON se.EventID = e.EventID AND se.SessionTypeID = st.SessionTypeID
JOIN TireCompounds tc ON tc.Compound = r.compound;

SELECT
    compound AS original_compound,
    SUBSTRING_INDEX(compound, ',', 1) AS corrected_compound
FROM raw_staging
WHERE compound LIKE '%,%';

COMMIT;
ROLLBACK;

START TRANSACTION;
INSERT INTO Laps (StintID, LapNumber, LapDuration, TireAge)
SELECT sti.StintID, r.lap_number, r.lap_duration, r.tire_age
FROM raw_staging r
JOIN Seasons s ON s.Season = r.season
JOIN Circuits c ON c.CircuitName = r.circuit
JOIN 
	Events e ON e.EventName = r.event_name
	AND e.CircuitID = c.CircuitID
	AND e.SeasonID  = s.SeasonID
JOIN 
	SessionTypes st ON st.SessionType = r.session_type
JOIN 
	Sessions se ON se.EventID = e.EventID
	AND se.SessionTypeID = st.SessionTypeID
JOIN 
	Stints sti ON sti.SessionID = se.SessionID
	AND sti.DriverNumber = r.driver_number
	AND sti.StintNumber = r.stint_fixed;
                     
COMMIT;
ROLLBACK;

-- PHASE 3

-- Views

-- base view
CREATE OR REPLACE VIEW view_lap_details AS
SELECT
	l.LapID,
    sea.SeasonID,
    sea.Season,
    ci.CircuitID,
    ci.CircuitName,
    ev.EventID,
    ev.EventName,
    ss.SessionID,
    stp.SessionTypeID,
    stp.SessionType,
    d.DriverNumber,
    d.DriverName,
    sti.StintID,
    sti.StintNumber,
    tc.CompoundID,
    tc.Compound,
    l.LapNumber,
    l.LapDuration,
    l.TireAge
FROM Laps l
JOIN Stints sti ON sti.StintID = l.StintID
JOIN Sessions ss ON ss.SessionID = sti.SessionID
JOIN SessionTypes stp ON stp.SessionTypeID = ss.SessionTypeID
JOIN Events ev ON ev.EventID = ss.EventID
JOIN Seasons sea ON sea.SeasonID = ev.SeasonID
JOIN Circuits ci ON ci.CircuitID = ev.CircuitID
JOIN Drivers d ON d.DriverNumber = sti.DriverNumber
JOIN TireCompounds tc ON tc.CompoundID = sti.CompoundID;

CREATE OR REPLACE VIEW view_driver_summary AS
SELECT 
	DriverNumber,
	DriverName,
    COUNT(*) AS TotalLaps,
    COUNT(DISTINCT SessionID) AS Sessions,
    COUNT(DISTINCT SeasonID) AS Seasons
FROM view_lap_details
GROUP BY DriverNumber, DriverName;

-- stint summary
CREATE OR REPLACE VIEW view_stint_summary AS
SELECT
	Season,
    EventName,
    CircuitName,
    SessionType,
    DriverName,
    StintNumber,
    Compound,
    COUNT(*) AS Laps,
    MIN(LapDuration) AS FastestLap,
    AVG(LapDuration) AS AvgLap,
    MAX(TireAge) AS MaxTireAge
FROM view_lap_details
GROUP BY Season, EventName, CircuitName, SessionType, DriverName, StintNumber, Compound, StintID;

-- stored procedures
-- dropdowns for the GUI
CREATE OR REPLACE VIEW view_seasons AS SELECT DISTINCT Season FROM Seasons ORDER BY Season;
CREATE OR REPLACE VIEW view_events AS SELECT DISTINCT EventName FROM Events;
CREATE OR REPLACE VIEW view_stints AS SELECT DISTINCT StintNumber FROM Stints;
CREATE OR REPLACE VIEW view_laps AS SELECT DISTINCT LapNumber FROM Laps;
CREATE OR REPLACE VIEW view_circuits AS SELECT DISTINCT CircuitName FROM Circuits ORDER BY CircuitName;
CREATE OR REPLACE VIEW view_sessions AS SELECT DISTINCT SessionType FROM SessionTypes ORDER BY SessionType;
CREATE OR REPLACE VIEW view_drivers AS SELECT DriverName, DriverNumber FROM Drivers ORDER BY DriverName;
CREATE OR REPLACE VIEW view_compounds AS SELECT DISTINCT Compound FROM TireCompounds ORDER BY Compound;

CREATE OR REPLACE VIEW public_lap_details AS
SELECT Season, EventName, CircuitName, SessionType, DriverName, DriverNumber, LapNumber, LapDuration, Compound, TireAge, StintNumber
FROM view_lap_details;

-- users and permissions
CREATE USER IF NOT EXISTS 'db_admin'@'localhost' IDENTIFIED BY 'admin123';
CREATE USER IF NOT EXISTS 'data_analyst'@'localhost' IDENTIFIED BY 'dataanalyst123';
CREATE USER IF NOT EXISTS 'standard_user'@'localhost' IDENTIFIED BY 'standarduser123';

GRANT ALL PRIVILEGES ON formula1.* TO 'db_admin'@'localhost' WITH GRANT OPTION;
GRANT CREATE USER ON *.* TO 'db_admin'@'localhost';

GRANT SELECT ON formula1.view_seasons TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_sessions TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_drivers TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_compounds TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_events TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_stints TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_laps TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.public_lap_details TO 'data_analyst'@'localhost';
GRANT SELECT ON formula1.view_lap_details TO 'data_analyst'@'localhost';
GRANT EXECUTE ON PROCEDURE formula1.list_gui_filter TO 'data_analyst'@'localhost';
GRANT EXECUTE ON PROCEDURE formula1.sp_update_lap_time_by_key TO 'data_analyst'@'localhost';
GRANT EXECUTE ON PROCEDURE formula1.sp_add_driver TO 'data_analyst'@'localhost';

GRANT SELECT ON formula1.view_seasons TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_sessions TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_drivers TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_compounds TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_events TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_stints TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.view_laps TO 'standard_user'@'localhost';
GRANT SELECT ON formula1.public_lap_details TO 'standard_user'@'localhost';

FLUSH PRIVILEGES;

DELIMITER //
CREATE PROCEDURE list_gui_filter (
	IN sp_season YEAR,
    IN sp_event VARCHAR(50),
    IN sp_session VARCHAR(50),
    IN sp_driver VARCHAR(50),
    IN sp_lapNumber INT,
    IN sp_compound VARCHAR(50),
    IN sp_stint INT
)
BEGIN
	SELECT 
		Season,
		EventName,
		SessionType,
		DriverName,
        LapNumber,
        LapDuration,
        Compound,
        TireAge,
		StintNumber
	FROM view_lap_details
    WHERE 
		(sp_season IS NULL OR Season = sp_season)
        AND (sp_event IS NULL OR EventName = sp_event)
        AND (sp_session IS NULL OR SessionType = sp_session)
        AND (sp_driver IS NULL OR DriverName = sp_driver)
        AND (sp_lapNumber IS NULL OR LapNumber = sp_lapNumber)
        AND (sp_compound IS NULL OR Compound = sp_compound)
        AND (sp_stint IS NULL OR StintNumber = sp_stint)
	ORDER BY Season, EventName, SessionType, DriverName, StintNumber, Compound, LapNumber;
END//
DELIMITER ;
DELIMITER //
CREATE PROCEDURE sp_update_lap_time_by_key (
    IN p_season        YEAR,
    IN p_event         VARCHAR(50),
    IN p_session       VARCHAR(50),
    IN p_driver_number INT,
    IN p_lap           INT,
    IN p_duration      DECIMAL(10,3)
)
BEGIN
	IF p_duration IS NULL OR p_duration <= 0 OR p_duration > 600 THEN
		SIGNAL SQLSTATE '45000'
		SET MESSAGE_TEXT = 'Lap duration must be between 0 and 600 seconds';
    END IF;
    UPDATE Laps l
    JOIN Stints sti ON sti.StintID = l.StintID
    JOIN Sessions se ON se.SessionID = sti.SessionID
    JOIN SessionTypes stp ON stp.SessionTypeID = se.SessionTypeID
    JOIN Events e ON e.EventID = se.EventID
    JOIN Seasons s ON s.SeasonID = e.SeasonID
    SET l.LapDuration = p_duration
    WHERE s.Season = p_season
		AND e.EventName = p_event
		AND stp.SessionType = p_session
		AND sti.DriverNumber = p_driver_number
		AND l.LapNumber = p_lap;
    IF ROW_COUNT() = 0 THEN
        SIGNAL SQLSTATE '45000'
		SET MESSAGE_TEXT = 'No lap updated (not found, or the value was unchanged)';
    END IF;
END//

CREATE PROCEDURE sp_add_driver (
	IN p_number INT,
    IN p_name   VARCHAR(50)
)
BEGIN
	IF p_number IS NULL OR p_number <= 0 OR p_name IS NULL OR TRIM(p_name) = '' THEN
        SIGNAL SQLSTATE '45000'
		SET MESSAGE_TEXT = 'A positive driver number and a driver code are required';
    END IF;
	INSERT INTO Drivers (DriverNumber, DriverName) VALUES (p_number, UPPER(TRIM(p_name)));
END//
DELIMITER ;