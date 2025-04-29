TACKLING_FIELD_WEIGHTS_BY_ROLE = {
    "central_defender": {"defensive_3rd": 0.75, "middle_3rd": 0.2, "attacking_3rd": 0.05},
    "ball_playing_defender": {"defensive_3rd": 0.65, "middle_3rd": 0.3, "attacking_3rd": 0.05},
    "no_nonsense_center_back": {"defensive_3rd": 0.75, "middle_3rd": 0.2, "attacking_3rd": 0.05},
    "sweeper": {"defensive_3rd": 0.6, "middle_3rd": 0.35, "attacking_3rd": 0.05},

    "full_back": {"defensive_3rd": 0.5, "middle_3rd": 0.4, "attacking_3rd": 0.1},
    "wing_back": {"defensive_3rd": 0.45, "middle_3rd": 0.4, "attacking_3rd": 0.15},
    "inverted_wing_back": {"defensive_3rd": 0.4, "middle_3rd": 0.45, "attacking_3rd": 0.15},
    "no_nonsense_full_back": {"defensive_3rd": 0.6, "middle_3rd": 0.35, "attacking_3rd": 0.05},
    "complete_wing_back": {"defensive_3rd": 0.4, "middle_3rd": 0.4, "attacking_3rd": 0.2},

    "defensive_midfielder": {"defensive_3rd": 0.4, "middle_3rd": 0.5, "attacking_3rd": 0.1},
    "anchor_man": {"defensive_3rd": 0.45, "middle_3rd": 0.5, "attacking_3rd": 0.05},
    "ball_winning_midfielder": {"defensive_3rd": 0.4, "middle_3rd": 0.5, "attacking_3rd": 0.1},
    "deep_lying_playmaker": {"defensive_3rd": 0.35, "middle_3rd": 0.6, "attacking_3rd": 0.05},
    "half_back": {"defensive_3rd": 0.5, "middle_3rd": 0.45, "attacking_3rd": 0.05},
    "regista": {"defensive_3rd": 0.3, "middle_3rd": 0.6, "attacking_3rd": 0.1},
    "roaming_playmaker": {"defensive_3rd": 0.3, "middle_3rd": 0.5, "attacking_3rd": 0.2},
    "segundo_volante": {"defensive_3rd": 0.3, "middle_3rd": 0.45, "attacking_3rd": 0.25},

    "central_midfielder": {"defensive_3rd": 0.3, "middle_3rd": 0.5, "attacking_3rd": 0.2},
    "box_to_box_midfielder": {"defensive_3rd": 0.25, "middle_3rd": 0.5, "attacking_3rd": 0.25},
    "carrilero": {"defensive_3rd": 0.3, "middle_3rd": 0.5, "attacking_3rd": 0.2},
    "mezzala": {"defensive_3rd": 0.2, "middle_3rd": 0.5, "attacking_3rd": 0.3},
    "wide_midfielder": {"defensive_3rd": 0.2, "middle_3rd": 0.5, "attacking_3rd": 0.3},

    "inverted_winger": {"defensive_3rd": 0.1, "middle_3rd": 0.4, "attacking_3rd": 0.5},
    "wide_playmaker": {"defensive_3rd": 0.15, "middle_3rd": 0.5, "attacking_3rd": 0.35},
    "attacking_midfielder": {"defensive_3rd": 0.1, "middle_3rd": 0.4, "attacking_3rd": 0.5},
    "shadow_striker": {"defensive_3rd": 0.05, "middle_3rd": 0.3, "attacking_3rd": 0.65},
    "advanced_playmaker": {"defensive_3rd": 0.15, "middle_3rd": 0.5, "attacking_3rd": 0.35},
    "trequartista": {"defensive_3rd": 0.1, "middle_3rd": 0.4, "attacking_3rd": 0.5},
    "enganche": {"defensive_3rd": 0.1, "middle_3rd": 0.45, "attacking_3rd": 0.45},
    "raumdeuter": {"defensive_3rd": 0.05, "middle_3rd": 0.35, "attacking_3rd": 0.6},

    "winger": {"defensive_3rd": 0.1, "middle_3rd": 0.35, "attacking_3rd": 0.55},
    "inside_forward": {"defensive_3rd": 0.1, "middle_3rd": 0.3, "attacking_3rd": 0.6},
    "defensive_winger": {"defensive_3rd": 0.3, "middle_3rd": 0.4, "attacking_3rd": 0.3},

    "advanced_forward": {"defensive_3rd": 0.05, "middle_3rd": 0.25, "attacking_3rd": 0.7},
    "deep_lying_forward": {"defensive_3rd": 0.1, "middle_3rd": 0.4, "attacking_3rd": 0.5},
    "target_forward": {"defensive_3rd": 0.05, "middle_3rd": 0.3, "attacking_3rd": 0.65},
    "poacher": {"defensive_3rd": 0.05, "middle_3rd": 0.2, "attacking_3rd": 0.75},
    "pressing_forward": {"defensive_3rd": 0.1, "middle_3rd": 0.3, "attacking_3rd": 0.6},
    "false_nine": {"defensive_3rd": 0.1, "middle_3rd": 0.4, "attacking_3rd": 0.5}
}

DEFAULT_TACKLING_FIELD_WEIGHTS = {"defensive_3rd": 0.33, "middle_3rd": 0.34, "attacking_3rd": 0.33}
