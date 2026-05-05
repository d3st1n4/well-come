from models import Business, UserProfile
from services import LocalCommercePlatform


def main() -> None:
    platform = LocalCommercePlatform()

    # Create user profile data with a zipcode entered by the user
    user = UserProfile(
        username="jdoe",
        name="Jane Doe",
        email="jane.doe@example.com",
        phone_number="555-0123",
        password="securepassword123"
    )
    platform.add_user(user)
    platform.set_user_zipcode("jdoe", "94110")

    # Track location only by the user-entered zipcode stored temporarily
    print("User location zipcode:", platform.get_user_location("jdoe"))

    # Add business listings
    platform.add_business(Business(id="b1", name="Urban Thread", category="Clothing"))
    platform.add_business(Business(id="b2", name="Coffee Exchange", category="Cafe"))
    platform.add_business(Business(id="b3", name="Fox Point Grocers", category="Groceries"))

    # Record anonymized analytics events
    platform.record_purchase("jdoe", "b1")
    platform.record_purchase("jdoe", "b1")
    platform.record_purchase("jdoe", "b2")
    platform.record_reward_event("jdoe", "b3")

    # Award loyalty points and history
    platform.award_loyalty_points("jdoe", "b1", 10, "First purchase reward")
    platform.award_loyalty_points("jdoe", "b2", 5, "Coffee loyalty reward")
    platform.award_loyalty_points("jdoe", "b3", 30, "Grocery loyalty reward")

    # Show generic featured businesses before opting in
    print("Featured businesses before opt-in:")
    for business, metrics in platform.get_featured_businesses():
        print(f"- {business.name}: purchases={metrics.purchase_count}, rewards={metrics.reward_count}, points={metrics.loyalty_points_distributed}")

    # Opt the user into tailored featured businesses
    platform.set_tailored_features_opt_in("jdoe", True)
    print("Tailored featured businesses after opt-in:")
    for business, metrics in platform.get_featured_businesses("jdoe"):
        print(f"- {business.name}: purchases={metrics.purchase_count}, rewards={metrics.reward_count}, points={metrics.loyalty_points_distributed}")

    # Loyalty points stored on business-side by user profile
    print("Loyalty balances:", platform.get_user_loyalty_balance("jdoe"))

    # User can wipe loyalty data at any point
    platform.wipe_loyalty_data("jdoe")
    print("Loyalty after wipe:", platform.get_user_loyalty_balance("jdoe"))

    # User can also wipe all data entirely
    platform.wipe_all_user_data("jdoe")
    print("User exists after full wipe:", platform.get_user("jdoe") is not None)
    print("Location after full wipe:", platform.get_user_location("jdoe"))


if __name__ == "__main__":
    main()
