DEFAULT_DRIBBLING_WEIGHTS = {
    "dribbling_success": 0.25,
    "carrying_quality": 0.35,
    "dribbling_impact": 0.25,
    "possession_risk": 0.15
}

DRIBBLING_WEIGHTS_BY_ROLE = {
    # Defensive Roles
    "central_defender": {"dribbling_success": 0.2, "carrying_quality": 0.45, "dribbling_impact": 0.2, "possession_risk": 0.15},
    "ball_playing_defender": {"dribbling_success": 0.25, "carrying_quality": 0.5, "dribbling_impact": 0.15, "possession_risk": 0.1},
    "no_nonsense_center_back": {"dribbling_success": 0.2, "carrying_quality": 0.5, "dribbling_impact": 0.1, "possession_risk": 0.2},
    "sweeper": {"dribbling_success": 0.25, "carrying_quality": 0.4, "dribbling_impact": 0.25, "possession_risk": 0.1},

    # Full Backs
    "full_back": {"dribbling_success": 0.3, "carrying_quality": 0.45, "dribbling_impact": 0.15, "possession_risk": 0.1},
    "wing_back": {"dribbling_success": 0.35, "carrying_quality": 0.4, "dribbling_impact": 0.2, "possession_risk": 0.05},
    "inverted_wing_back": {"dribbling_success": 0.3, "carrying_quality": 0.35, "dribbling_impact": 0.3, "possession_risk": 0.05},
    "no_nonsense_full_back": {"dribbling_success": 0.2, "carrying_quality": 0.45, "dribbling_impact": 0.15, "possession_risk": 0.2},
    "complete_wing_back": {"dribbling_success": 0.35, "carrying_quality": 0.4, "dribbling_impact": 0.2, "possession_risk": 0.05},

    # Defensive Midfielders
    "defensive_midfielder": {"dribbling_success": 0.25, "carrying_quality": 0.4, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "anchor_man": {"dribbling_success": 0.2, "carrying_quality": 0.45, "dribbling_impact": 0.2, "possession_risk": 0.15},
    "ball_winning_midfielder": {"dribbling_success": 0.25, "carrying_quality": 0.35, "dribbling_impact": 0.25, "possession_risk": 0.15},

    # Playmakers and Advanced Midfielders
    "deep_lying_playmaker": {"dribbling_success": 0.25, "carrying_quality": 0.4, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "regista": {"dribbling_success": 0.25, "carrying_quality": 0.4, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "half_back": {"dribbling_success": 0.25, "carrying_quality": 0.4, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "roaming_playmaker": {"dribbling_success": 0.35, "carrying_quality": 0.35, "dribbling_impact": 0.25, "possession_risk": 0.05},
    "segundo_volante": {"dribbling_success": 0.35, "carrying_quality": 0.3, "dribbling_impact": 0.25, "possession_risk": 0.1},

    # Central Midfield
    "central_midfielder": {"dribbling_success": 0.3, "carrying_quality": 0.35, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "box_to_box_midfielder": {"dribbling_success": 0.35, "carrying_quality": 0.35, "dribbling_impact": 0.2, "possession_risk": 0.1},
    "carrilero": {"dribbling_success": 0.25, "carrying_quality": 0.45, "dribbling_impact": 0.2, "possession_risk": 0.1},
    "mezzala": {"dribbling_success": 0.35, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.05},

    # Wingers
    "wide_midfielder": {"dribbling_success": 0.3, "carrying_quality": 0.35, "dribbling_impact": 0.25, "possession_risk": 0.1},
    "inverted_winger": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.35, "possession_risk": 0.05},
    "wide_playmaker": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.35, "possession_risk": 0.05},
    "winger": {"dribbling_success": 0.4, "carrying_quality": 0.35, "dribbling_impact": 0.2, "possession_risk": 0.05},

    # Attacking Midfield
    "attacking_midfielder": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.1},
    "shadow_striker": {"dribbling_success": 0.3, "carrying_quality": 0.25, "dribbling_impact": 0.35, "possession_risk": 0.1},
    "advanced_playmaker": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.1},
    "trequartista": {"dribbling_success": 0.35, "carrying_quality": 0.25, "dribbling_impact": 0.35, "possession_risk": 0.05},
    "enganche": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.1},

    # Forwards
    "raumdeuter": {"dribbling_success": 0.25, "carrying_quality": 0.2, "dribbling_impact": 0.45, "possession_risk": 0.1},
    "inside_forward": {"dribbling_success": 0.3, "carrying_quality": 0.25, "dribbling_impact": 0.35, "possession_risk": 0.1},
    "defensive_winger": {"dribbling_success": 0.25, "carrying_quality": 0.25, "dribbling_impact": 0.25, "possession_risk": 0.25},
    "advanced_forward": {"dribbling_success": 0.35, "carrying_quality": 0.25, "dribbling_impact": 0.3, "possession_risk": 0.1},
    "deep_lying_forward": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.1},
    "target_forward": {"dribbling_success": 0.25, "carrying_quality": 0.25, "dribbling_impact": 0.3, "possession_risk": 0.2},
    "poacher": {"dribbling_success": 0.4, "carrying_quality": 0.3, "dribbling_impact": 0.25, "possession_risk": 0.05},
    "pressing_forward": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.25, "possession_risk": 0.15},
    "false_nine": {"dribbling_success": 0.3, "carrying_quality": 0.3, "dribbling_impact": 0.3, "possession_risk": 0.1}
}
