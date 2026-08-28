from enum import Enum
class Gender(str,Enum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"
    PREFER_NOT_TO_SAY = "Prefer not to Say"
    
class LikeAction(str, Enum):
    LIKE = "like"
    UNLIKE = "unlike"