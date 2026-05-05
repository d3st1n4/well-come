# _well, come!_ Basic Back-end Implementation

This directory contains the core backend code for managing the following functionality for my CSCI1952B Final Project, _well, come!_:

- User profiles (`username`, `name`, `email`, `phone_number`, `password`)
- Location data tracked solely by user-entered `zipcode` (not automatic device location)
- Zip codes are stored only temporarily for suggestion purposes, not permanently on the user profile
- Consumer trends based on aggregated business purchase and reward metrics
- Ability for users to opt in or out of tailored featured businesses
- Loyalty points tracked per business with the ability to wipe user loyalty data
- Complete data wipe feature to remove all user data from the platform

## Files

- `models.py` — data classes for users, businesses, metrics, loyalty history, and opt-in preferences
- `services.py` — in-memory platform implementation for profile handling, trend aggregation, loyalty operations, and tailored featured-business opt-in
- `example_usage.py` — sample script demonstrating how the backend is used

## Key Behavior

- `LocalCommercePlatform.get_user_location(username)` returns only the stored zipcode.
- Featured businesses are derived from aggregate purchase/reward counts, not user-specific records.
- Loyalty points are stored by business side and attached to a user profile.
- `wipe_loyalty_data(username)` clears the user's loyalty balances and history.
- `wipe_all_user_data(username)` completely removes the user and all associated data from the platform.

## Running the example

```bash
python3 example_usage.py
```
