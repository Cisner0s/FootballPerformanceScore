# config/defensive_internal_weights.py

DEFENSIVE_WEIGHTS_BY_ROLE = {
    "central_defender": {
        "tackling": 0.1, "interceptions": 0.15, "blocks": 0.15,
        "clearances": 0.25, "aerial_duels": 0.2, "ground_duels": 0.15
    },
    "ball_playing_defender": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.2, "aerial_duels": 0.2, "ground_duels": 0.2
    },
    "no_nonsense_center_back": {
        "tackling": 0.05, "interceptions": 0.1, "blocks": 0.2,
        "clearances": 0.35, "aerial_duels": 0.2, "ground_duels": 0.1
    },
    "sweeper": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.15,
        "clearances": 0.2, "aerial_duels": 0.15, "ground_duels": 0.2
    },
    "full_back": {
        "tackling": 0.2, "interceptions": 0.15, "blocks": 0.15,
        "clearances": 0.15, "aerial_duels": 0.15, "ground_duels": 0.2
    },
    "wing_back": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.15, "aerial_duels": 0.15, "ground_duels": 0.2
    },
    "inverted_wing_back": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.15, "aerial_duels": 0.15, "ground_duels": 0.2
    },
    "no_nonsense_full_back": {
        "tackling": 0.15, "interceptions": 0.15, "blocks": 0.2,
        "clearances": 0.25, "aerial_duels": 0.15, "ground_duels": 0.1
    },
    "complete_wing_back": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.15, "aerial_duels": 0.15, "ground_duels": 0.2
    },
    "defensive_midfielder": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.1, "aerial_duels": 0.2, "ground_duels": 0.2
    },
    "anchor_man": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.1, "aerial_duels": 0.2, "ground_duels": 0.2
    },
    "ball_winning_midfielder": {
        "tackling": 0.25, "interceptions": 0.25, "blocks": 0.1,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.15
    },
    "deep_lying_playmaker": {
        "tackling": 0.1, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.1, "ground_duels": 0.4
    },
    "half_back": {
        "tackling": 0.2, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.25
    },
    "regista": {
        "tackling": 0.1, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.1, "ground_duels": 0.4
    },
    "roaming_playmaker": {
        "tackling": 0.15, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.3
    },
    "segundo_volante": {
        "tackling": 0.2, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.25
    },
    "central_midfielder": {
        "tackling": 0.2, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.25
    },
    "box_to_box_midfielder": {
        "tackling": 0.2, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.25
    },
    "carrilero": {
        "tackling": 0.2, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.25
    },
    "mezzala": {
        "tackling": 0.15, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.35
    },
    "wide_midfielder": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "inverted_winger": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "wide_playmaker": {
        "tackling": 0.1, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.45
    },
    "attacking_midfielder": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "shadow_striker": {
        "tackling": 0.15, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.45
    },
    "advanced_playmaker": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "trequartista": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "enganche": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "raumdeuter": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "winger": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "inside_forward": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "defensive_winger": {
        "tackling": 0.15, "interceptions": 0.2, "blocks": 0.1,
        "clearances": 0.1, "aerial_duels": 0.15, "ground_duels": 0.3
    },
    "advanced_forward": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "deep_lying_forward": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "target_forward": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "poacher": {
        "tackling": 0.1, "interceptions": 0.2, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.5
    },
    "pressing_forward": {
        "tackling": 0.25, "interceptions": 0.3, "blocks": 0.1,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.2
    },
    "false_nine": {
        "tackling": 0.1, "interceptions": 0.25, "blocks": 0.05,
        "clearances": 0.05, "aerial_duels": 0.1, "ground_duels": 0.45
    }
}

DEFAULT_DEFENSIVE_WEIGHTS = {
    "tackling": 0.15, "interceptions": 0.15, "blocks": 0.15,
    "clearances": 0.15, "aerial_duels": 0.2, "ground_duels": 0.2
}