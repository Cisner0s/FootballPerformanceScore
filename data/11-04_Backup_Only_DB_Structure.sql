-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 11-04-2025 a las 17:17:46
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `football_performance_score_database`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `goalkeeper_ratings`
--

CREATE TABLE `goalkeeper_ratings` (
  `player_id` int(11) NOT NULL,
  `role_id` int(11) NOT NULL,
  `match_id` int(11) NOT NULL,
  `rating` float DEFAULT NULL,
  `basic_performance` float DEFAULT NULL,
  `out_of_area_actions` float DEFAULT NULL,
  `footwork` float DEFAULT NULL,
  `reliability` float DEFAULT NULL,
  `discipline` float DEFAULT NULL,
  `offensive_participation` float DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `goalkeeper_stats`
--

CREATE TABLE `goalkeeper_stats` (
  `goalkeeper_stats_id` int(11) NOT NULL,
  `player_id` int(11) DEFAULT NULL,
  `match_id` int(11) DEFAULT NULL,
  `minutes_played` int(11) NOT NULL,
  `gk_shots_on_target_against` int(11) DEFAULT NULL,
  `gk_goals_against` int(11) DEFAULT NULL,
  `gk_saves` int(11) DEFAULT NULL,
  `gk_save_pct` float DEFAULT NULL,
  `gk_psxg` float DEFAULT NULL,
  `gk_passes_completed_launched` int(11) DEFAULT NULL,
  `gk_passes_launched` int(11) DEFAULT NULL,
  `gk_passes_pct_launched` float DEFAULT NULL,
  `gk_passes` int(11) DEFAULT NULL,
  `gk_passes_throws` int(11) DEFAULT NULL,
  `gk_pct_passes_launched` float DEFAULT NULL,
  `gk_passes_length_avg` float DEFAULT NULL,
  `gk_goal_kicks` int(11) DEFAULT NULL,
  `gk_pct_goal_kicks_launched` float DEFAULT NULL,
  `gk_goal_kick_length_avg` float DEFAULT NULL,
  `gk_crosses` int(11) DEFAULT NULL,
  `gk_crosses_stopped` int(11) DEFAULT NULL,
  `gk_crosses_stopped_pct` float DEFAULT NULL,
  `gk_def_actions_outside_pen_area` int(11) DEFAULT NULL,
  `gk_avg_distance_def_actions` float DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `leagues`
--

CREATE TABLE `leagues` (
  `league_id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `league_code` varchar(25) NOT NULL,
  `country` varchar(100) DEFAULT NULL,
  `image_path` varchar(500) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `league_metrics`
--

CREATE TABLE `league_metrics` (
  `metric_id` int(11) NOT NULL,
  `league_id` int(11) NOT NULL,
  `metric_name` varchar(100) NOT NULL,
  `metric_value` float NOT NULL,
  `calculated_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `matches`
--

CREATE TABLE `matches` (
  `match_id` int(11) NOT NULL,
  `match_code` varchar(50) DEFAULT NULL,
  `home_team_id` int(11) NOT NULL,
  `away_team_id` int(11) NOT NULL,
  `match_date` datetime NOT NULL,
  `home_score` int(11) NOT NULL,
  `away_score` int(11) NOT NULL,
  `stadium` varchar(100) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `match_link` varchar(500) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `match_metrics`
--

CREATE TABLE `match_metrics` (
  `metric_id` int(11) NOT NULL,
  `match_id` int(11) NOT NULL,
  `metric_name` varchar(100) NOT NULL,
  `metric_value` float NOT NULL,
  `calculated_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `players`
--

CREATE TABLE `players` (
  `player_id` int(11) NOT NULL,
  `team_id` int(11) DEFAULT NULL,
  `player_code` varchar(100) NOT NULL,
  `first_name` varchar(50) NOT NULL,
  `last_name` varchar(50) NOT NULL,
  `nationality` varchar(100) DEFAULT NULL,
  `birth_date` date DEFAULT NULL,
  `image_path` varchar(500) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `player_metrics`
--

CREATE TABLE `player_metrics` (
  `metric_id` int(11) NOT NULL,
  `player_id` int(11) NOT NULL,
  `match_id` int(11) DEFAULT NULL,
  `metric_name` varchar(100) NOT NULL,
  `metric_value` float NOT NULL,
  `calculated_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `player_positions`
--

CREATE TABLE `player_positions` (
  `player_id` int(11) NOT NULL,
  `position_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `player_positions_in_match`
--

CREATE TABLE `player_positions_in_match` (
  `player_id` int(11) NOT NULL,
  `match_id` int(11) NOT NULL,
  `position_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `positions`
--

CREATE TABLE `positions` (
  `position_id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL,
  `abbreviation` varchar(5) NOT NULL,
  `description` varchar(500) NOT NULL,
  `name_es` varchar(100) NOT NULL,
  `abbreviation_es` varchar(10) NOT NULL,
  `description_es` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `position_roles`
--

CREATE TABLE `position_roles` (
  `position_id` int(11) NOT NULL,
  `role_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ratings`
--

CREATE TABLE `ratings` (
  `rating_id` int(11) NOT NULL,
  `player_id` int(11) DEFAULT NULL,
  `position_id` int(11) DEFAULT NULL,
  `role_id` int(11) DEFAULT NULL,
  `match_id` int(11) DEFAULT NULL,
  `rating` float NOT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `roles`
--

CREATE TABLE `roles` (
  `role_id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` varchar(500) NOT NULL,
  `name_es` varchar(50) NOT NULL,
  `description_es` varchar(500) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats`
--

CREATE TABLE `stats` (
  `stats_id` int(11) NOT NULL,
  `player_id` int(11) DEFAULT NULL,
  `match_id` int(11) DEFAULT NULL,
  `jersey_number` int(11) DEFAULT NULL,
  `minutes_played` int(11) NOT NULL,
  `goals` int(11) DEFAULT NULL,
  `assists` int(11) DEFAULT NULL,
  `yellow_cards` int(11) DEFAULT NULL,
  `red_cards` int(11) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_defensive_actions`
--

CREATE TABLE `stats_defensive_actions` (
  `stats_defensive_actions_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `tackles` int(11) DEFAULT NULL,
  `tackles_won` int(11) DEFAULT NULL,
  `tackles_def_3rd` int(11) DEFAULT NULL,
  `tackles_mid_3rd` int(11) DEFAULT NULL,
  `tackles_att_3rd` int(11) DEFAULT NULL,
  `challenge_won` int(11) DEFAULT NULL,
  `challenges` int(11) DEFAULT NULL,
  `challenge_tackles_pct` float DEFAULT NULL,
  `challenges_lost` int(11) DEFAULT NULL,
  `blocks` int(11) DEFAULT NULL,
  `blocked_shots` int(11) DEFAULT NULL,
  `blocked_passes` int(11) DEFAULT NULL,
  `interceptions` int(11) DEFAULT NULL,
  `tackles_interceptions` int(11) DEFAULT NULL,
  `clearances` int(11) DEFAULT NULL,
  `errors` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_miscellaneous`
--

CREATE TABLE `stats_miscellaneous` (
  `stats_miscellaneous_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `cards_yellow_red` int(11) DEFAULT NULL,
  `fouls_committed` int(11) DEFAULT NULL,
  `fouls_drawn` int(11) DEFAULT NULL,
  `offsides` int(11) DEFAULT NULL,
  `penalty_kicks_won` int(11) DEFAULT NULL,
  `penalty_kicks_conceded` int(11) DEFAULT NULL,
  `own_goals` int(11) DEFAULT NULL,
  `ball_recoveries` int(11) DEFAULT NULL,
  `aerials_won` int(11) DEFAULT NULL,
  `aerials_lost` int(11) DEFAULT NULL,
  `aerials_won_pct` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_passing`
--

CREATE TABLE `stats_passing` (
  `stats_passing_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `pass_completion_pct` float DEFAULT NULL,
  `passes_total_distance` int(11) DEFAULT NULL,
  `passes_progressive_distance` int(11) DEFAULT NULL,
  `passes_completed_short` int(11) DEFAULT NULL,
  `passes_attempted_short` int(11) DEFAULT NULL,
  `pass_completion_pct_short` float DEFAULT NULL,
  `passes_completed_medium` int(11) DEFAULT NULL,
  `passes_attempted_medium` int(11) DEFAULT NULL,
  `pass_completion_pct_medium` float DEFAULT NULL,
  `passes_completed_long` int(11) DEFAULT NULL,
  `passes_attempted_long` int(11) DEFAULT NULL,
  `pass_completion_pct_long` float DEFAULT NULL,
  `expected_assisted_goals` float DEFAULT NULL,
  `expected_assists` float DEFAULT NULL,
  `key_passes` int(11) DEFAULT NULL,
  `passes_into_final_third` int(11) DEFAULT NULL,
  `passes_into_penalty_area` int(11) DEFAULT NULL,
  `crosses_into_penalty_area` int(11) DEFAULT NULL,
  `progressive_passes` int(11) DEFAULT NULL,
  `passes_completed` int(11) DEFAULT NULL,
  `passes_attempted` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_pass_types`
--

CREATE TABLE `stats_pass_types` (
  `stats_pass_types_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `passes_live` int(11) DEFAULT NULL,
  `passes_dead` int(11) DEFAULT NULL,
  `passes_free_kicks` int(11) DEFAULT NULL,
  `through_balls` int(11) DEFAULT NULL,
  `passes_switches` int(11) DEFAULT NULL,
  `crosses` int(11) DEFAULT NULL,
  `throw_ins` int(11) DEFAULT NULL,
  `corner_kicks` int(11) DEFAULT NULL,
  `corner_kicks_in` int(11) DEFAULT NULL,
  `corner_kicks_out` int(11) DEFAULT NULL,
  `corner_kicks_straight` int(11) DEFAULT NULL,
  `passes_completed` int(11) DEFAULT NULL,
  `passes_offside` int(11) DEFAULT NULL,
  `passes_blocked` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_possession`
--

CREATE TABLE `stats_possession` (
  `stats_possession_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `touches` int(11) DEFAULT NULL,
  `touches_def_pen_area` int(11) DEFAULT NULL,
  `touches_def_3rd` int(11) DEFAULT NULL,
  `touches_mid_3rd` int(11) DEFAULT NULL,
  `touches_att_3rd` int(11) DEFAULT NULL,
  `touches_att_pen_area` int(11) DEFAULT NULL,
  `touches_live_ball` int(11) DEFAULT NULL,
  `take_ons_attempted` int(11) DEFAULT NULL,
  `take_ons_successful` int(11) DEFAULT NULL,
  `take_ons_successful_pct` float DEFAULT NULL,
  `take_ons_tackled` int(11) DEFAULT NULL,
  `take_ons_tackled_pct` float DEFAULT NULL,
  `carries` int(11) DEFAULT NULL,
  `carries_distance` int(11) DEFAULT NULL,
  `carries_progressive_distance` int(11) DEFAULT NULL,
  `progressive_carries` int(11) DEFAULT NULL,
  `carries_into_final_third` int(11) DEFAULT NULL,
  `carries_into_penalty_area` int(11) DEFAULT NULL,
  `miscontrols` int(11) DEFAULT NULL,
  `dispossessed` int(11) DEFAULT NULL,
  `passes_received` int(11) DEFAULT NULL,
  `progressive_passes_received` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `stats_summary`
--

CREATE TABLE `stats_summary` (
  `stats_summary_id` int(11) NOT NULL,
  `stats_id` int(11) DEFAULT NULL,
  `penalties_scored` int(11) DEFAULT NULL,
  `penalties_attempted` int(11) DEFAULT NULL,
  `shots` int(11) DEFAULT NULL,
  `shots_on_target` int(11) DEFAULT NULL,
  `xG` float DEFAULT NULL,
  `npxG` float DEFAULT NULL,
  `shot_creating_actions` int(11) DEFAULT NULL,
  `goal_creating_actions` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `teams`
--

CREATE TABLE `teams` (
  `team_id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `league_id` int(11) DEFAULT NULL,
  `team_code` varchar(25) NOT NULL,
  `manager` varchar(100) DEFAULT NULL,
  `image_path` varchar(500) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `team_metrics`
--

CREATE TABLE `team_metrics` (
  `metric_id` int(11) NOT NULL,
  `team_id` int(11) NOT NULL,
  `league_id` int(11) NOT NULL,
  `metric_name` varchar(100) NOT NULL,
  `metric_value` float NOT NULL,
  `calculated_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `goalkeeper_ratings`
--
ALTER TABLE `goalkeeper_ratings`
  ADD PRIMARY KEY (`player_id`,`role_id`,`match_id`),
  ADD UNIQUE KEY `unique_goalkeeper_rating` (`player_id`,`role_id`,`match_id`),
  ADD KEY `role_id` (`role_id`),
  ADD KEY `match_id` (`match_id`);

--
-- Indices de la tabla `goalkeeper_stats`
--
ALTER TABLE `goalkeeper_stats`
  ADD PRIMARY KEY (`goalkeeper_stats_id`),
  ADD KEY `player_id` (`player_id`),
  ADD KEY `match_id` (`match_id`);

--
-- Indices de la tabla `leagues`
--
ALTER TABLE `leagues`
  ADD PRIMARY KEY (`league_id`),
  ADD UNIQUE KEY `league_code` (`league_code`);

--
-- Indices de la tabla `league_metrics`
--
ALTER TABLE `league_metrics`
  ADD PRIMARY KEY (`metric_id`),
  ADD UNIQUE KEY `metric_name` (`metric_name`,`league_id`),
  ADD KEY `league_id` (`league_id`);

--
-- Indices de la tabla `matches`
--
ALTER TABLE `matches`
  ADD PRIMARY KEY (`match_id`),
  ADD UNIQUE KEY `match_link` (`match_link`),
  ADD KEY `home_team_id` (`home_team_id`),
  ADD KEY `away_team_id` (`away_team_id`);

--
-- Indices de la tabla `match_metrics`
--
ALTER TABLE `match_metrics`
  ADD PRIMARY KEY (`metric_id`),
  ADD UNIQUE KEY `unique_match_metric` (`match_id`,`metric_name`);

--
-- Indices de la tabla `players`
--
ALTER TABLE `players`
  ADD PRIMARY KEY (`player_id`),
  ADD KEY `team_id` (`team_id`);

--
-- Indices de la tabla `player_metrics`
--
ALTER TABLE `player_metrics`
  ADD PRIMARY KEY (`metric_id`),
  ADD UNIQUE KEY `unique_player_metric` (`player_id`,`match_id`,`metric_name`),
  ADD KEY `match_id` (`match_id`);

--
-- Indices de la tabla `player_positions`
--
ALTER TABLE `player_positions`
  ADD PRIMARY KEY (`player_id`,`position_id`),
  ADD KEY `position_id` (`position_id`);

--
-- Indices de la tabla `player_positions_in_match`
--
ALTER TABLE `player_positions_in_match`
  ADD PRIMARY KEY (`player_id`,`match_id`,`position_id`),
  ADD KEY `match_id` (`match_id`),
  ADD KEY `position_id` (`position_id`);

--
-- Indices de la tabla `positions`
--
ALTER TABLE `positions`
  ADD PRIMARY KEY (`position_id`),
  ADD UNIQUE KEY `name` (`name`),
  ADD UNIQUE KEY `abbreviation` (`abbreviation`),
  ADD UNIQUE KEY `description` (`description`);

--
-- Indices de la tabla `position_roles`
--
ALTER TABLE `position_roles`
  ADD PRIMARY KEY (`position_id`,`role_id`),
  ADD KEY `role_id` (`role_id`);

--
-- Indices de la tabla `ratings`
--
ALTER TABLE `ratings`
  ADD PRIMARY KEY (`rating_id`),
  ADD KEY `player_id` (`player_id`),
  ADD KEY `position_id` (`position_id`),
  ADD KEY `role_id` (`role_id`),
  ADD KEY `match_id` (`match_id`);

--
-- Indices de la tabla `roles`
--
ALTER TABLE `roles`
  ADD PRIMARY KEY (`role_id`),
  ADD UNIQUE KEY `name` (`name`),
  ADD UNIQUE KEY `description` (`description`);

--
-- Indices de la tabla `stats`
--
ALTER TABLE `stats`
  ADD PRIMARY KEY (`stats_id`),
  ADD KEY `player_id` (`player_id`),
  ADD KEY `match_id` (`match_id`);

--
-- Indices de la tabla `stats_defensive_actions`
--
ALTER TABLE `stats_defensive_actions`
  ADD PRIMARY KEY (`stats_defensive_actions_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `stats_miscellaneous`
--
ALTER TABLE `stats_miscellaneous`
  ADD PRIMARY KEY (`stats_miscellaneous_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `stats_passing`
--
ALTER TABLE `stats_passing`
  ADD PRIMARY KEY (`stats_passing_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `stats_pass_types`
--
ALTER TABLE `stats_pass_types`
  ADD PRIMARY KEY (`stats_pass_types_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `stats_possession`
--
ALTER TABLE `stats_possession`
  ADD PRIMARY KEY (`stats_possession_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `stats_summary`
--
ALTER TABLE `stats_summary`
  ADD PRIMARY KEY (`stats_summary_id`),
  ADD KEY `stats_id` (`stats_id`);

--
-- Indices de la tabla `teams`
--
ALTER TABLE `teams`
  ADD PRIMARY KEY (`team_id`),
  ADD UNIQUE KEY `name` (`name`),
  ADD UNIQUE KEY `team_code` (`team_code`),
  ADD KEY `league_id` (`league_id`);

--
-- Indices de la tabla `team_metrics`
--
ALTER TABLE `team_metrics`
  ADD PRIMARY KEY (`metric_id`),
  ADD UNIQUE KEY `unique_metric_team` (`metric_name`,`team_id`),
  ADD KEY `team_id` (`team_id`),
  ADD KEY `league_id` (`league_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `goalkeeper_stats`
--
ALTER TABLE `goalkeeper_stats`
  MODIFY `goalkeeper_stats_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `leagues`
--
ALTER TABLE `leagues`
  MODIFY `league_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `league_metrics`
--
ALTER TABLE `league_metrics`
  MODIFY `metric_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `matches`
--
ALTER TABLE `matches`
  MODIFY `match_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `match_metrics`
--
ALTER TABLE `match_metrics`
  MODIFY `metric_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `players`
--
ALTER TABLE `players`
  MODIFY `player_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `player_metrics`
--
ALTER TABLE `player_metrics`
  MODIFY `metric_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `positions`
--
ALTER TABLE `positions`
  MODIFY `position_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `ratings`
--
ALTER TABLE `ratings`
  MODIFY `rating_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `roles`
--
ALTER TABLE `roles`
  MODIFY `role_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats`
--
ALTER TABLE `stats`
  MODIFY `stats_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_defensive_actions`
--
ALTER TABLE `stats_defensive_actions`
  MODIFY `stats_defensive_actions_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_miscellaneous`
--
ALTER TABLE `stats_miscellaneous`
  MODIFY `stats_miscellaneous_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_passing`
--
ALTER TABLE `stats_passing`
  MODIFY `stats_passing_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_pass_types`
--
ALTER TABLE `stats_pass_types`
  MODIFY `stats_pass_types_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_possession`
--
ALTER TABLE `stats_possession`
  MODIFY `stats_possession_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `stats_summary`
--
ALTER TABLE `stats_summary`
  MODIFY `stats_summary_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `teams`
--
ALTER TABLE `teams`
  MODIFY `team_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `team_metrics`
--
ALTER TABLE `team_metrics`
  MODIFY `metric_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `goalkeeper_ratings`
--
ALTER TABLE `goalkeeper_ratings`
  ADD CONSTRAINT `goalkeeper_ratings_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `goalkeeper_ratings_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `position_roles` (`role_id`),
  ADD CONSTRAINT `goalkeeper_ratings_ibfk_3` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

--
-- Filtros para la tabla `goalkeeper_stats`
--
ALTER TABLE `goalkeeper_stats`
  ADD CONSTRAINT `goalkeeper_stats_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `goalkeeper_stats_ibfk_2` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

--
-- Filtros para la tabla `league_metrics`
--
ALTER TABLE `league_metrics`
  ADD CONSTRAINT `league_metrics_ibfk_1` FOREIGN KEY (`league_id`) REFERENCES `leagues` (`league_id`);

--
-- Filtros para la tabla `matches`
--
ALTER TABLE `matches`
  ADD CONSTRAINT `matches_ibfk_1` FOREIGN KEY (`home_team_id`) REFERENCES `teams` (`team_id`),
  ADD CONSTRAINT `matches_ibfk_2` FOREIGN KEY (`away_team_id`) REFERENCES `teams` (`team_id`);

--
-- Filtros para la tabla `match_metrics`
--
ALTER TABLE `match_metrics`
  ADD CONSTRAINT `match_metrics_ibfk_1` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Filtros para la tabla `players`
--
ALTER TABLE `players`
  ADD CONSTRAINT `players_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`team_id`);

--
-- Filtros para la tabla `player_metrics`
--
ALTER TABLE `player_metrics`
  ADD CONSTRAINT `player_metrics_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `player_metrics_ibfk_2` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Filtros para la tabla `player_positions`
--
ALTER TABLE `player_positions`
  ADD CONSTRAINT `player_positions_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `player_positions_ibfk_2` FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`);

--
-- Filtros para la tabla `player_positions_in_match`
--
ALTER TABLE `player_positions_in_match`
  ADD CONSTRAINT `player_positions_in_match_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `player_positions_in_match_ibfk_2` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`),
  ADD CONSTRAINT `player_positions_in_match_ibfk_3` FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`);

--
-- Filtros para la tabla `position_roles`
--
ALTER TABLE `position_roles`
  ADD CONSTRAINT `position_roles_ibfk_1` FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`),
  ADD CONSTRAINT `position_roles_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `roles` (`role_id`);

--
-- Filtros para la tabla `ratings`
--
ALTER TABLE `ratings`
  ADD CONSTRAINT `ratings_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `ratings_ibfk_2` FOREIGN KEY (`position_id`) REFERENCES `positions` (`position_id`),
  ADD CONSTRAINT `ratings_ibfk_3` FOREIGN KEY (`role_id`) REFERENCES `roles` (`role_id`),
  ADD CONSTRAINT `ratings_ibfk_4` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

--
-- Filtros para la tabla `stats`
--
ALTER TABLE `stats`
  ADD CONSTRAINT `stats_ibfk_1` FOREIGN KEY (`player_id`) REFERENCES `players` (`player_id`),
  ADD CONSTRAINT `stats_ibfk_2` FOREIGN KEY (`match_id`) REFERENCES `matches` (`match_id`);

--
-- Filtros para la tabla `stats_defensive_actions`
--
ALTER TABLE `stats_defensive_actions`
  ADD CONSTRAINT `stats_defensive_actions_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `stats_miscellaneous`
--
ALTER TABLE `stats_miscellaneous`
  ADD CONSTRAINT `stats_miscellaneous_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `stats_passing`
--
ALTER TABLE `stats_passing`
  ADD CONSTRAINT `stats_passing_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `stats_pass_types`
--
ALTER TABLE `stats_pass_types`
  ADD CONSTRAINT `stats_pass_types_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `stats_possession`
--
ALTER TABLE `stats_possession`
  ADD CONSTRAINT `stats_possession_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `stats_summary`
--
ALTER TABLE `stats_summary`
  ADD CONSTRAINT `stats_summary_ibfk_1` FOREIGN KEY (`stats_id`) REFERENCES `stats` (`stats_id`);

--
-- Filtros para la tabla `teams`
--
ALTER TABLE `teams`
  ADD CONSTRAINT `teams_ibfk_1` FOREIGN KEY (`league_id`) REFERENCES `leagues` (`league_id`);

--
-- Filtros para la tabla `team_metrics`
--
ALTER TABLE `team_metrics`
  ADD CONSTRAINT `team_metrics_ibfk_1` FOREIGN KEY (`team_id`) REFERENCES `teams` (`team_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `team_metrics_ibfk_2` FOREIGN KEY (`league_id`) REFERENCES `leagues` (`league_id`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
