from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from models import Business, BusinessMetrics, LoyaltyEntry, UserProfile


class LocalCommercePlatform:
    """In-memory backend for user profiles, location tracking, consumer trends, and loyalty points."""

    def __init__(self) -> None:
        self.users: Dict[str, UserProfile] = {}
        self.businesses: Dict[str, Business] = {}
        self.metrics: Dict[str, BusinessMetrics] = defaultdict(BusinessMetrics)
        self.loyalty_balances: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.loyalty_history: Dict[str, List[LoyaltyEntry]] = defaultdict(list)
        self.temporary_zipcode: Dict[str, str] = {}

    # User profile management
    def add_user(self, user: UserProfile) -> None:
        self.users[user.username] = user

    def get_user(self, username: str) -> Optional[UserProfile]:
        return self.users.get(username)

    def set_user_zipcode(self, username: str, zipcode: str) -> None:
        user = self.get_user(username)
        if not user:
            raise KeyError(f"User not found: {username}")
        self.temporary_zipcode[username] = zipcode

    def update_user_zipcode(self, username: str, zipcode: str) -> None:
        """Alias for setting a user-entered zipcode without persistent storage."""
        self.set_user_zipcode(username, zipcode)

    def clear_user_zipcode(self, username: str) -> None:
        self.temporary_zipcode.pop(username, None)

    def get_user_location(self, username: str) -> Optional[str]:
        return self.temporary_zipcode.get(username)

    def set_tailored_features_opt_in(self, username: str, enabled: bool) -> None:
        user = self.get_user(username)
        if not user:
            raise KeyError(f"User not found: {username}")
        user.tailored_features_opt_in = enabled

    def is_tailored_features_opted_in(self, username: str) -> bool:
        user = self.get_user(username)
        if not user:
            raise KeyError(f"User not found: {username}")
        return user.tailored_features_opt_in

    # Business and trend data
    def add_business(self, business: Business) -> None:
        self.businesses[business.id] = business

    def get_business(self, business_id: str) -> Optional[Business]:
        return self.businesses.get(business_id)

    def record_purchase(self, username: str, business_id: str, quantity: int = 1) -> None:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        if business_id not in self.businesses:
            raise KeyError(f"Business not found: {business_id}")
        self.metrics[business_id].purchase_count += quantity

    def record_reward_event(self, username: str, business_id: str, reward_count: int = 1) -> None:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        if business_id not in self.businesses:
            raise KeyError(f"Business not found: {business_id}")
        self.metrics[business_id].reward_count += reward_count

    def award_loyalty_points(self, username: str, business_id: str, points: int, description: str) -> None:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        if business_id not in self.businesses:
            raise KeyError(f"Business not found: {business_id}")
        self.loyalty_balances[username][business_id] += points
        self.loyalty_history[username].append(
            LoyaltyEntry(
                business_id=business_id,
                points=points,
                timestamp=datetime.utcnow(),
                description=description,
            )
        )
        self.metrics[business_id].loyalty_points_distributed += points

    def get_user_loyalty_balance(self, username: str) -> Dict[str, int]:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        return dict(self.loyalty_balances[username])

    def get_user_loyalty_history(self, username: str) -> List[LoyaltyEntry]:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        return list(self.loyalty_history[username])

    def wipe_loyalty_data(self, username: str) -> None:
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        self.loyalty_balances[username].clear()
        self.loyalty_history[username].clear()

    def wipe_all_user_data(self, username: str) -> None:
        """Completely remove all data associated with a user, including profile, location, and loyalty data."""
        if username not in self.users:
            raise KeyError(f"User not found: {username}")
        # Remove user profile
        del self.users[username]
        # Clear temporary location data
        self.temporary_zipcode.pop(username, None)
        # Clear loyalty data
        self.loyalty_balances.pop(username, None)
        self.loyalty_history.pop(username, None)

    # Consumer trends and featured businesses
    def get_featured_businesses(
        self,
        username: Optional[str] = None,
        limit: int = 5,
    ) -> List[Tuple[Business, BusinessMetrics]]:
        """
        Returns featured businesses.

        If the user is opted in to tailored features, the platform will boost business
        rankings using the user's loyalty history on top of anonymized popularity metrics.
        Otherwise, it returns the generic popularity-based featured businesses.
        """
        if username and self.get_user(username) and self.is_tailored_features_opted_in(username):
            return self._get_tailored_featured_businesses(username, limit)
        return self._get_generic_featured_businesses(limit)

    def _get_generic_featured_businesses(self, limit: int = 5) -> List[Tuple[Business, BusinessMetrics]]:
        ranked = sorted(
            self.businesses.values(),
            key=lambda business: (
                self.metrics[business.id].purchase_count + self.metrics[business.id].reward_count,
                self.metrics[business.id].loyalty_points_distributed,
            ),
            reverse=True,
        )
        return [(business, self.metrics[business.id]) for business in ranked[:limit]]

    def _get_tailored_featured_businesses(self, username: str, limit: int = 5) -> List[Tuple[Business, BusinessMetrics]]:
        loyalty_balance = self.get_user_loyalty_balance(username)

        def business_score(business: Business) -> Tuple[float, int]:
            popularity = self.metrics[business.id].purchase_count + self.metrics[business.id].reward_count
            tailored_bonus = loyalty_balance.get(business.id, 0) / 10.0
            return (popularity + tailored_bonus, self.metrics[business.id].loyalty_points_distributed)

        ranked = sorted(
            self.businesses.values(),
            key=business_score,
            reverse=True,
        )
        return [(business, self.metrics[business.id]) for business in ranked[:limit]]

    def get_business_metrics(self, business_id: str) -> Optional[BusinessMetrics]:
        return self.metrics.get(business_id)
