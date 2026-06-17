from decimal import Decimal, InvalidOperation
import datetime
from typing import Dict, List, Tuple
from journey_planner.assembly.models import JourneyRequest
from journey_planner.validators import add_error
from journey_planner.repositories import GovernorateRepository, CategoryRepository

def validate_journey_request(data: dict) -> Tuple[JourneyRequest | None, Dict[str, List[str]]]:
    """
    Validates the journey request dictionary.
    Returns a tuple of (JourneyRequest | None, dict of errors).
    """
    errors: Dict[str, List[str]] = {}

    # 1. budget_journey
    budget_val = data.get("budget_journey")
    budget_decimal = None
    if budget_val is None:
        add_error(errors, "budget_journey", "This field is required.")
    else:
        try:
            budget_decimal = Decimal(str(budget_val))
            if budget_decimal <= 0:
                add_error(errors, "budget_journey", "Must be greater than zero.")
        except (ValueError, InvalidOperation):
            add_error(errors, "budget_journey", "Must be a valid number.")

    # 2. start_date and end_date
    start_date_val = data.get("start_date")
    end_date_val = data.get("end_date")
    
    start_date = None
    end_date = None

    if not start_date_val:
        add_error(errors, "start_date", "This field is required.")
    else:
        try:
            if isinstance(start_date_val, datetime.date) and not isinstance(start_date_val, datetime.datetime):
                start_date = start_date_val
            else:
                start_date = datetime.date.fromisoformat(str(start_date_val))
        except ValueError:
            add_error(errors, "start_date", "Must be a valid date in YYYY-MM-DD format.")

    if not end_date_val:
        add_error(errors, "end_date", "This field is required.")
    else:
        try:
            if isinstance(end_date_val, datetime.date) and not isinstance(end_date_val, datetime.datetime):
                end_date = end_date_val
            else:
                end_date = datetime.date.fromisoformat(str(end_date_val))
        except ValueError:
            add_error(errors, "end_date", "Must be a valid date in YYYY-MM-DD format.")

    # Validate date range and journey_days if both dates parsed successfully
    if start_date and end_date:
        if start_date > end_date:
            add_error(errors, "start_date", "start_date must not be after end_date.")
        else:
            journey_days = (end_date - start_date).days + 1
            if not (1 <= journey_days <= 7):
                add_error(errors, "journey_days", f"Journey duration must be between 1 and 7 days. Got {journey_days} days.")

    # 3. governorate_id
    gov_id = data.get("governorate_id")
    if gov_id is None:
        add_error(errors, "governorate_id", "This field is required.")
    else:
        try:
            gov_id = int(gov_id)
            if not GovernorateRepository.exists(gov_id):
                add_error(errors, "governorate_id", f"Governorate with id {gov_id} does not exist.")
        except (ValueError, TypeError):
            add_error(errors, "governorate_id", "Must be an integer.")

    # 4. interest_category_ids
    cat_ids = data.get("interest_category_ids")
    if cat_ids is None:
        add_error(errors, "interest_category_ids", "This field is required.")
    elif not isinstance(cat_ids, list):
        add_error(errors, "interest_category_ids", "Must be a list of integers.")
    elif not (1 <= len(cat_ids) <= 3):
        add_error(errors, "interest_category_ids", "Must contain between 1 and 3 categories.")
    else:
        validated_cat_ids = []
        for cid in cat_ids:
            try:
                cid = int(cid)
                if not CategoryRepository.exists(cid):
                    add_error(errors, "interest_category_ids", f"Category with id {cid} does not exist.")
                else:
                    validated_cat_ids.append(cid)
            except (ValueError, TypeError):
                add_error(errors, "interest_category_ids", "Each category ID must be an integer.")
        cat_ids = validated_cat_ids

    # 5. places_per_day
    ppd = data.get("places_per_day")
    if ppd is None:
        add_error(errors, "places_per_day", "This field is required.")
    else:
        try:
            ppd = int(ppd)
            if ppd <= 0:
                add_error(errors, "places_per_day", "Must be greater than zero.")
        except (ValueError, TypeError):
            add_error(errors, "places_per_day", "Must be an integer.")

    if errors:
        return None, errors

    # Construct and return JourneyRequest
    return JourneyRequest(
        budget_journey=budget_decimal,
        start_date=start_date,
        end_date=end_date,
        governorate_id=gov_id,
        interest_category_ids=cat_ids,
        places_per_day=ppd
    ), {}
