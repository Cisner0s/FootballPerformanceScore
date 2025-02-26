from gk_rating_calculation import get_goalkeeper_stats, calculate_goalkeeper_score, save_rating

def main():
    player_id = input("Ingrese el ID del portero: ")
    match_id = input("Ingrese el ID del partido: ")

    stats = get_goalkeeper_stats(player_id, match_id)

    if not stats:
        print("No hay datos para este portero en este partido.")
        return

    final_score, scores = calculate_goalkeeper_score(stats)

    if final_score is not None:
        print(f"Puntuación final del portero: {final_score:.2f}")
        save_rating(player_id, match_id, scores, final_score)

if __name__ == "__main__":
    main()
