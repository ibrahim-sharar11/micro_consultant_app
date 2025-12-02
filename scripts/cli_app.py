from app.core import generate_sop

def main():
    print("Micro-Consultant CLI")
    print("--------------------")

    desc = input("Describe your business: ").strip()

    sop_type = input(
        "SOP type (general/opening_closing/customer_service/hiring/training) [general]: "
    ).strip() or "general"

    result = generate_sop(desc, sop_type=sop_type)

    print("\n=== SOP OUTPUT ===\n")
    print(result)

if __name__ == "__main__":
    main()
