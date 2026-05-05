from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List


@dataclass
class UserProfile:
    username: str
    name: str
    email: str
    phone_number: str
    password: str
    tailored_features_opt_in: bool = False


@dataclass
class Business:
    id: str
    name: str
    category: str
    description: str = ""
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class BusinessMetrics:
    purchase_count: int = 0
    reward_count: int = 0
    loyalty_points_distributed: int = 0


@dataclass
class LoyaltyEntry:
    business_id: str
    points: int
    timestamp: datetime
    description: str
