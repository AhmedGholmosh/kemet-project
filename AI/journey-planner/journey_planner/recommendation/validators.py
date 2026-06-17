from journey_planner.models import User, Governorate, UserInterest

def validate_recommendation_request(data: dict) -> dict:
    errors = {}
    
    # 1. Presence check
    if "user_id" not in data:
        errors["user_id"] = ["This field is required"]
    if "governorate_id" not in data:
        errors["governorate_id"] = ["This field is required"]
        
    # 2. Type/value check
    def is_pos_int(val):
        if isinstance(val, bool):
            return False
        if not isinstance(val, int):
            return False
        return val > 0

    if "user_id" in data:
        u_id = data["user_id"]
        if not is_pos_int(u_id):
            errors["user_id"] = ["Must be a positive integer"]
            
    if "governorate_id" in data:
        g_id = data["governorate_id"]
        if not is_pos_int(g_id):
            errors["governorate_id"] = ["Must be a positive integer"]
            
    # If there are any validation errors on presence or types, return them immediately
    if errors:
        return errors
        
    # 3. Database existence checks
    user_id = data["user_id"]
    gov_id = data["governorate_id"]
    
    user_exists = User.objects.filter(pk=user_id).exists()
    gov_exists = Governorate.objects.filter(pk=gov_id).exists()
    
    if not user_exists:
        errors["user_id"] = [f"User with ID {user_id} does not exist"]
    if not gov_exists:
        errors["governorate_id"] = [f"Governorate with ID {gov_id} does not exist"]
        
    # Interest check (only if user exists and no prior user_id error)
    if user_exists and "user_id" not in errors:
        has_interests = UserInterest.objects.filter(user_id=user_id).exists()
        if not has_interests:
            errors["user_id"] = ["User has no saved interests. Please add interests before requesting recommendations."]
            
    return errors
