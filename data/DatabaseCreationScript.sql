-- Create database. If it already exist it will be eliminated.
DROP DATABASE IF EXISTS football_performance_score_database;
CREATE DATABASE football_performance_score_database CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE football_performance_score_database;

CREATE TABLE `leagues` (
  `league_id` int PRIMARY KEY AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `league_code` varchar(25) UNIQUE NOT NULL,
  `country` varchar(100),
  `image_path` VARCHAR(500)
);

CREATE TABLE `teams` (
  `team_id` int PRIMARY KEY AUTO_INCREMENT,
  `name` varchar(100) UNIQUE NOT NULL,
  `league_id` int ,
  `team_code` varchar(25) UNIQUE NOT NULL,
  `manager` varchar(100),
  `image_path` VARCHAR(500),
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE `players` (
  `player_id` int PRIMARY KEY AUTO_INCREMENT,
  `team_id` int,
  `player_code` varchar(100) NOT NULL,
  `first_name` varchar(50) NOT NULL,
  `last_name` varchar(50) NOT NULL,
  `nationality` varchar(100),
  `birth_date` DATE,
  `image_path` VARCHAR(500),
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE `positions` (
  `position_id` int PRIMARY KEY AUTO_INCREMENT,
  `name` varchar(50) UNIQUE NOT NULL,
  `abbreviation` varchar(5) UNIQUE NOT NULL,
  `description` varchar(500) UNIQUE NOT NULL
);

CREATE TABLE `player_positions` (
  `player_id` int,
  `position_id` int,
  PRIMARY KEY (`player_id`, `position_id`)
);

CREATE TABLE `roles` (
  `role_id` int PRIMARY KEY AUTO_INCREMENT,
  `name` varchar(100) UNIQUE NOT NULL,
  `description` varchar(500) UNIQUE NOT NULL
);

CREATE TABLE `position_roles` (
  `position_id` int,
  `role_id` int,
  PRIMARY KEY (`position_id`, `role_id`)
);

CREATE TABLE `ratings` (
  `rating_id` int PRIMARY KEY AUTO_INCREMENT,
  `player_id` int,
  `position_id` int,
  `role_id` int,
  `match_id` int,
  `rating` float NOT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE `matches` (
  `match_id` int PRIMARY KEY AUTO_INCREMENT,
  `home_team_id` int NOT NULL,
  `away_team_id` int NOT NULL,
  `match_date` datetime NOT NULL,
  `home_score` int NOT NULL,
  `away_score` int NOT NULL,
  `stadium` varchar(100),
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE `stats` (
  `stats_id` int PRIMARY KEY AUTO_INCREMENT,
  `player_id` int,
  `match_id` int,
  `minutes_played` int NOT NULL,
  `goals` int,
  `assists` int,
  `yellow_cards` int,
  `red_cards` int,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE `stats_summary` (
  `stats_summary_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `goals` int,
  `assists` int,
  `yellow_cards` int,
  `red_cards` int,
  `penalties_scored` int,
  `penalties_attempted` int,
  `shots` int,
  `shots_on_target` int,
  `touches` int,
  `tackles` int,
  `interceptions` int,
  `blocks` int,
  `xG` float,
  `npxG` float,
  `xAG` float,
  `shot_creating_actions` int,
  `goal_creating_actions` int,
  `passes_completed` int,
  `passes_attempted` int,
  `pass_completion_rate` float,
  `progressive_passes` int,
  `carries` int,
  `progressive_carries` int,
  `take_ons_attempted` int,
  `take_ons_successful` int
);

CREATE TABLE `stats_passing` (
  `stats_passing_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `passes_completed` int,
  `passes_attempted` int,
  `pass_completion_pct` float,
  `passes_total_distance` int,
  `passes_progressive_distance` int,
  `passes_completed_short` int,
  `passes_attempted_short` int,
  `pass_completion_pct_short` float,
  `passes_completed_medium` int,
  `passes_attempted_medium` int,
  `pass_completion_pct_medium` float,
  `passes_completed_long` int,
  `passes_attempted_long` int,
  `pass_completion_pct_long` float,
  `assists` int,
  `expected_assisted_goals` float,
  `expected_assists` float,
  `key_passes` int,
  `passes_into_final_third` int,
  `passes_into_penalty_area` int,
  `crosses_into_penalty_area` int,
  `progressive_passes` int
);

CREATE TABLE `stats_pass_types` (
  `stats_pass_types_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `passes_live` int,
  `passes_dead` int,
  `passes_free_kicks` int,
  `through_balls` int,
  `passes_switches` int,
  `crosses` int,
  `throw_ins` int,
  `corner_kicks` int,
  `corner_kicks_in` int,
  `corner_kicks_out` int,
  `corner_kicks_straight` int,
  `passes_completed` int,
  `passes_offside` int,
  `passes_blocked` int
);

CREATE TABLE `stats_defensive_actions` (
  `stats_defensive_actions_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `tackles` int,
  `tackles_won` int,
  `tackles_def_3rd` int,
  `tackles_mid_3rd` int,
  `tackles_att_3rd` int,
  `challenge_won` int,
  `challenges` int,
  `challenge_tackles_pct` float,
  `challenges_lost` int,
  `blocks` int,
  `blocked_shots` int,
  `blocked_passes` int,
  `interceptions` int,
  `tackles_interceptions` int,
  `clearances` int,
  `errors` int
);

CREATE TABLE `stats_possession` (
  `stats_possession_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `touches` int,
  `touches_def_pen_area` int,
  `touches_def_3rd` int,
  `touches_mid_3rd` int,
  `touches_att_3rd` int,
  `touches_att_pen_area` int,
  `touches_live_ball` int,
  `take_ons_attempted` int,
  `take_ons_successful` int,
  `take_ons_successful_pct` float,
  `take_ons_tackled` int,
  `take_ons_tackled_pct` float,
  `carries` int,
  `carries_distance` int,
  `carries_progressive_distance` int,
  `progressive_carries` int,
  `carries_into_final_third` int,
  `carries_into_penalty_area` int,
  `miscontrols` int,
  `dispossessed` int,
  `passes_received` int,
  `progressive_passes_received` int
);

CREATE TABLE `stats_miscellaneous` (
  `stats_miscellaneous_id` int PRIMARY KEY AUTO_INCREMENT,
  `stats_id` int,
  `cards_yellow` int,
  `cards_red` int,
  `cards_yellow_red` int,
  `fouls_committed` int,
  `fouls_drawn` int,
  `offsides` int,
  `crosses` int,
  `interceptions` int,
  `tackles_won` int,
  `penalty_kicks_won` int,
  `penalty_kicks_conceded` int,
  `own_goals` int,
  `ball_recoveries` int,
  `aerials_won` int,
  `aerials_lost` int,
  `aerials_won_pct` float
);

CREATE TABLE `goalkeeper_stats` (
  `goalkeeper_stats_id` int PRIMARY KEY AUTO_INCREMENT,
  `player_id` int,
  `match_id` int,
  `minutes_played` int NOT NULL,
  `gk_shots_on_target_against` int,
  `gk_goals_against` int,
  `gk_saves` int,
  `gk_save_pct` float,
  `gk_psxg` float,
  `gk_passes_completed_launched` int,
  `gk_passes_launched` int,
  `gk_passes_pct_launched` float,
  `gk_passes` int,
  `gk_passes_throws` int,
  `gk_pct_passes_launched` float,
  `gk_passes_length_avg` float,
  `gk_goal_kicks` int,
  `gk_pct_goal_kicks_launched` float,
  `gk_goal_kick_length_avg` float,
  `gk_crosses` int,
  `gk_crosses_stopped` int,
  `gk_crosses_stopped_pct` float,
  `gk_def_actions_outside_pen_area` int,
  `gk_avg_distance_def_actions` float,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE `teams` ADD FOREIGN KEY (`league_id`) REFERENCES `leagues` (`league_id`);

ALTER TABLE `players` ADD FOREIGN KEY (`team_id`) REFERENCES `teams` (`team_id`);

ALTER TABLE `player_positions` ADD FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`);

ALTER TABLE `player_positions` ADD FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`);

ALTER TABLE `position_roles` ADD FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`);

ALTER TABLE `position_roles` ADD FOREIGN KEY (`role_id`) REFERENCES `roles` (`role_id`);

ALTER TABLE `ratings` ADD FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`);

ALTER TABLE `ratings` ADD FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`);

ALTER TABLE `ratings` ADD FOREIGN KEY (`role_id`) REFERENCES `roles` (`role_id`);

ALTER TABLE `ratings` ADD FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

ALTER TABLE `matches` ADD FOREIGN KEY (`home_team_id`) REFERENCES `teams` (`team_id`);

ALTER TABLE `matches` ADD FOREIGN KEY (`away_team_id`) REFERENCES `teams` (`team_id`);

ALTER TABLE `stats` ADD FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`);

ALTER TABLE `stats` ADD FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

ALTER TABLE `stats_summary` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `stats_passing` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `stats_pass_types` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `stats_defensive_actions` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `stats_possession` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `stats_miscellaneous` ADD FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

ALTER TABLE `goalkeeper_stats` ADD FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`);

ALTER TABLE `goalkeeper_stats` ADD FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);


INSERT INTO `positions` (`name`, `abbreviation`, `description`) VALUES
('Goalkeeper', 'GK', 'The player responsible for guarding the goal.'),
('Center Back', 'CB', 'A central defender focusing on clearing balls and marking opponents.'),
('Left Back', 'LB', 'A defender positioned on the left side of the defense.'),
('Right Back', 'RB', 'A defender positioned on the right side of the defense.'),
('Full Back', 'FB', 'A versatile defender covering the flanks.'),
('Defender', 'DF', 'A general term for players in the defensive line.'),
('Defensive Midfielder', 'DM', 'A midfielder prioritizing defensive duties and ball recovery.'),
('Central Midfielder', 'CM', 'A central player contributing to both defense and attack.'),
('Left Midfielder', 'LM', 'A midfielder positioned on the left side.'),
('Right Midfielder', 'RM', 'A midfielder positioned on the right side.'),
('Wide Midfielder', 'WM', 'A midfielder operating on the flanks.'),
('Attacking Midfielder', 'AM', 'Positioned behind the forwards to create and finish chances.'),
('Midfielder', 'MF', 'A general term for central or versatile midfield players.'),
('Left Winger', 'LW', 'An attacking player operating on the left wing.'),
('Right Winger', 'RW', 'An attacking player operating on the right wing.'),
('Forward', 'FW', 'The primary goal-scoring player.');


INSERT INTO `roles` (`name`, `description`) VALUES
-- Goalkeeper roles
('Goalkeeper', 'A traditional keeper prioritizing shot-stopping and positioning.'),
('Sweeper Keeper', 'Combines goalkeeping with defensive duties, often leaving the area to intercept or distribute the ball.'),

-- Center Back / Defender roles
('Central Defender', 'A classic defender focused on clearing balls and marking opponents.'),
('Ball-Playing Defender', 'Combines defensive solidity with precise passing to initiate attacks.'),
('No-Nonsense Center Back', 'Focuses on clearing the ball without taking risks.'),
('Sweeper', 'Acts as a libero, covering behind other defenders.'),

-- Full Back / Left Back / Right Back roles
('Full Back', 'Primarily defensive, with occasional support in attack.'),
('Wing Back', 'More attacking, covering the entire flank for both offense and defense.'),
('Inverted Wing Back', 'Moves centrally rather than staying on the wing, aiding midfield.'),
('No-Nonsense Full Back', 'Prioritizes defensive solidity and clearing the ball.'),
('Complete Wing Back', 'A highly skilled wing back contributing to both attack and defense.'),

-- Defensive Midfielder roles
('Defensive Midfielder', 'Protects the defense and recovers the ball.'),
('Anchor Man', 'Maintains a fixed position to balance the defense.'),
('Ball-Winning Midfielder', 'Aggressively presses to recover the ball in midfield.'),
('Deep-Lying Playmaker', 'Organizes play from a deep position.'),
('Half Back', 'Operates between defense and midfield, almost as a third center back.'),
('Regista', 'A dynamic playmaker with freedom to move.'),
('Roaming Playmaker', 'Links defense and attack with freedom to roam.'),
('Segundo Volante', 'An offensive midfielder who supports from deep positions.'),

-- Central Midfielder roles
('Central Midfielder', 'A versatile player contributing to both defensive and offensive phases.'),
('Box-to-Box Midfielder', 'Covers the entire pitch, assisting in both attack and defense.'),
('Carrilero', 'Operates in wide areas, maintaining width.'),
('Mezzala', 'A creative midfielder positioned outside central areas in a diamond or trio.'),

-- Wide Midfielder / Left Midfielder / Right Midfielder roles
('Wide Midfielder', 'Balances attack and defense while playing on the flanks.'),
('Inverted Winger', 'Cuts inside from the wing to shoot or create.'),
('Wide Playmaker', 'Creates opportunities from wide areas.'),

-- Attacking Midfielder roles
('Attacking Midfielder', 'Plays behind the forwards, creating and finishing chances.'),
('Shadow Striker', 'Aggressively attacks from deep positions.'),
('Advanced Playmaker', 'Operates in advanced areas to create opportunities.'),
('Trequartista', 'A creative player with full freedom of movement.'),
('Enganche', 'A fixed playmaker focused on distributing the ball.'),
('Raumdeuter', 'Exploits spaces in the defense to create or finish chances.'),

-- Winger / Left Winger / Right Winger roles
('Winger', 'Stays wide, delivering crosses into the box.'),
('Inside Forward', 'Cuts inside with a focus on scoring goals.'),
('Defensive Winger', 'Supports defense while contributing to attack when possible.'),

-- Forward roles
('Advanced Forward', 'A primary goal scorer focused on leading the attack.'),
('Deep-Lying Forward', 'Drops deep to connect with midfield and create opportunities.'),
('Target Forward', 'Uses physical presence to hold up the ball and win aerial duels.'),
('Poacher', 'Specializes in scoring goals from close range.'),
('Pressing Forward', 'Presses defenders to regain possession.'),
('False Nine', 'Drops deep to create play from a forward position.');


INSERT INTO `position_roles` (`position_id`, `role_id`) VALUES
-- Goalkeeper (position_id = 1)
(1, 1), -- Goalkeeper
(1, 2), -- Sweeper Keeper

-- Center Back / Defender (position_id = 2, 6)
(2, 3), -- Central Defender
(2, 4), -- Ball-Playing Defender
(2, 5), -- No-Nonsense Center Back
(2, 6), -- Sweeper
(6, 3), -- Central Defender
(6, 4), -- Ball-Playing Defender
(6, 5), -- No-Nonsense Center Back
(6, 6), -- Sweeper

-- Full Back / Left Back / Right Back (position_id = 3, 4, 5)
(3, 7), -- Full Back
(3, 8), -- Wing Back
(3, 9), -- Inverted Wing Back
(3, 10), -- No-Nonsense Full Back
(3, 11), -- Complete Wing Back
(4, 7), -- Full Back
(4, 8), -- Wing Back
(4, 9), -- Inverted Wing Back
(4, 10), -- No-Nonsense Full Back
(4, 11), -- Complete Wing Back
(5, 7), -- Full Back
(5, 8), -- Wing Back
(5, 9), -- Inverted Wing Back
(5, 10), -- No-Nonsense Full Back
(5, 11), -- Complete Wing Back

-- Defensive Midfielder (position_id = 7)
(7, 12), -- Defensive Midfielder
(7, 13), -- Anchor Man
(7, 14), -- Ball-Winning Midfielder
(7, 15), -- Deep-Lying Playmaker
(7, 16), -- Half Back
(7, 17), -- Regista
(7, 18), -- Roaming Playmaker
(7, 19), -- Segundo Volante

-- Central Midfielder (position_id = 8)
(8, 20), -- Central Midfielder
(8, 21), -- Box-to-Box Midfielder
(8, 22), -- Carrilero
(8, 23), -- Mezzala

-- Wide Midfielder / Left Midfielder / Right Midfielder (position_id = 9, 10, 11)
(9, 24), -- Wide Midfielder
(9, 25), -- Inverted Winger
(9, 26), -- Wide Playmaker
(10, 24), -- Wide Midfielder
(10, 25), -- Inverted Winger
(10, 26), -- Wide Playmaker
(11, 24), -- Wide Midfielder
(11, 25), -- Inverted Winger
(11, 26), -- Wide Playmaker

-- Attacking Midfielder (position_id = 12)
(12, 27), -- Attacking Midfielder
(12, 28), -- Shadow Striker
(12, 29), -- Advanced Playmaker
(12, 30), -- Trequartista
(12, 31), -- Enganche
(12, 32), -- Raumdeuter

-- Winger / Left Winger / Right Winger (position_id = 13, 14, 15)
(13, 33), -- Winger
(13, 34), -- Inside Forward
(13, 35), -- Defensive Winger
(14, 33), -- Winger
(14, 34), -- Inside Forward
(14, 35), -- Defensive Winger
(15, 33), -- Winger
(15, 34), -- Inside Forward
(15, 35), -- Defensive Winger

-- Forward (position_id = 16)
(16, 36), -- Advanced Forward
(16, 37), -- Deep-Lying Forward
(16, 38), -- Target Forward
(16, 39), -- Poacher
(16, 40), -- Pressing Forward
(16, 41); -- False Nine


INSERT INTO `leagues` (`name`, `country`, `league_code`, `image_path`) VALUES
('Premier League', 'England','9', 'https://cdn.ssref.net/req/202411081/tlogo/fb/9.png'),
('La Liga', 'Spain','12', 'https://cdn.ssref.net/req/202411081/tlogo/fb/12.png'),
('Serie A', 'Italy','11', 'https://cdn.ssref.net/req/202411081/tlogo/fb/11.png'),
('Bundesliga', 'Germany','20', 'https://cdn.ssref.net/req/202411081/tlogo/fb/20.png'),
('Ligue 1', 'France','13', 'https://cdn.ssref.net/req/202411081/tlogo/fb/13.png');
