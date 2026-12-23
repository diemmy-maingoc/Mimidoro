from database import Database


def main():
    db = Database()

    monthly = db.get_monthly_stats()
    streak = db.get_study_streak()

    print("=== Mimidoro Statistics Test ===")

    print("\nMonthly Statistics")
    print("Sessions:", monthly["sessions"])
    print("Seconds:", monthly["seconds"])

    print("\nStudy Streak")
    print("Current:", streak["current"])
    print("Longest:", streak["longest"])


if __name__ == "__main__":
    main()