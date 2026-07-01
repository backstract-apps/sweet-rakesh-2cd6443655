from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    user_id: int
    achievement_code: str
    title: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    unlocked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    user_id: int
    achievement_code: str
    title: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    unlocked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Companies(BaseModel):
    name: str
    slug: str
    logo_url: Optional[str]=None
    description: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCompanies(BaseModel):
    name: str
    slug: str
    logo_url: Optional[str]=None
    description: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompanyQuestions(BaseModel):
    company_id: int
    question_id: int
    frequency: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCompanyQuestions(BaseModel):
    company_id: int
    question_id: int
    frequency: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyChallengeCompletions(BaseModel):
    user_id: int
    daily_challenge_id: int
    completed_at_dt: Optional[Any]=None


class ReadDailyChallengeCompletions(BaseModel):
    user_id: int
    daily_challenge_id: int
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyChallenges(BaseModel):
    question_id: int
    challenge_date_dt: Any
    xp_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDailyChallenges(BaseModel):
    question_id: int
    challenge_date_dt: Any
    xp_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Favorites(BaseModel):
    user_id: int
    question_id: int
    created_at_dt: Optional[Any]=None


class ReadFavorites(BaseModel):
    user_id: int
    question_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockInterviewQuestions(BaseModel):
    mock_session_id: int
    question_id: int
    question_order: int
    user_answer: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadMockInterviewQuestions(BaseModel):
    mock_session_id: int
    question_id: int
    question_order: int
    user_answer: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MockInterviewSessions(BaseModel):
    user_id: int
    company_id: Optional[Union[int, float]]=None
    duration_minutes: int
    score: Optional[Union[int, float]]=None
    feedback_text: Optional[str]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMockInterviewSessions(BaseModel):
    user_id: int
    company_id: Optional[Union[int, float]]=None
    duration_minutes: int
    score: Optional[Union[int, float]]=None
    feedback_text: Optional[str]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notes(BaseModel):
    user_id: int
    question_id: int
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotes(BaseModel):
    user_id: int
    question_id: int
    content: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuestionTopics(BaseModel):
    question_id: int
    topic_id: int
    created_at_dt: Optional[Any]=None


class ReadQuestionTopics(BaseModel):
    question_id: int
    topic_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Questions(BaseModel):
    title: str
    slug: str
    description: str
    difficulty: str
    leetcode_url: Optional[str]=None
    is_premium: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadQuestions(BaseModel):
    title: str
    slug: str
    description: str
    difficulty: str
    leetcode_url: Optional[str]=None
    is_premium: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Topics(BaseModel):
    name: str
    slug: str
    color: Optional[str]=None
    icon: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTopics(BaseModel):
    name: str
    slug: str
    color: Optional[str]=None
    icon: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    xp_total: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    target_company_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    xp_total: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    target_company_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProgress(BaseModel):
    user_id: int
    question_id: int
    status: str
    solved_at_dt: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProgress(BaseModel):
    user_id: int
    question_id: int
    status: str
    solved_at_dt: Optional[Any]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostQuestionTopics(BaseModel):
    question_id: int = Field(...)
    topic_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionTopicsId(BaseModel):
    id: str = Field(..., max_length=100)
    question_id: int = Field(...)
    topic_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuestions(BaseModel):
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=20)
    leetcode_url: Optional[str]=None
    is_premium: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: str = Field(..., max_length=100)
    difficulty: str = Field(..., max_length=20)
    leetcode_url: Optional[str]=None
    is_premium: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyChallenges(BaseModel):
    question_id: Union[int, float] = Field(...)
    challenge_date_dt: str = Field(..., max_length=100)
    xp_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    question_id: Union[int, float] = Field(...)
    challenge_date_dt: str = Field(..., max_length=100)
    xp_reward: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanyQuestions(BaseModel):
    company_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    frequency: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanyQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    frequency: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotes(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    content: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    content: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanies(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    logo_url: Optional[str]=None
    description: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompaniesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    logo_url: Optional[str]=None
    description: Optional[str]=None
    website_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTopics(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    color: Optional[str]=None
    icon: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTopicsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    color: Optional[str]=None
    icon: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    user_id: Union[int, float] = Field(...)
    achievement_code: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    unlocked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    achievement_code: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    unlocked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProgress(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    solved_at_dt: Optional[str]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    solved_at_dt: Optional[str]=None
    time_spent_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFavorites(BaseModel):
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFavoritesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockInterviewSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    company_id: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    score: Optional[Union[int, float]]=None
    feedback_text: Optional[str]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockInterviewSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    company_id: Optional[Union[int, float]]=None
    duration_minutes: Union[int, float] = Field(...)
    score: Optional[Union[int, float]]=None
    feedback_text: Optional[str]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyChallengeCompletions(BaseModel):
    user_id: Union[int, float] = Field(...)
    daily_challenge_id: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyChallengeCompletionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    daily_challenge_id: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    xp_total: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    target_company_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    xp_total: Optional[Union[int, float]]=None
    level: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    target_company_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMockInterviewQuestions(BaseModel):
    mock_session_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    question_order: Union[int, float] = Field(...)
    user_answer: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMockInterviewQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    mock_session_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    question_order: Union[int, float] = Field(...)
    user_answer: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetQuestionTopicsIdQueryParams(BaseModel):
    """Query parameter validation for get_question_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionTopicsIdQueryParams(BaseModel):
    """Query parameter validation for delete_question_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanyQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_company_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanyQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for get_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for delete_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTopicsIdQueryParams(BaseModel):
    """Query parameter validation for get_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTopicsIdQueryParams(BaseModel):
    """Query parameter validation for delete_topics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for get_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for delete_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockInterviewQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_interview_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockInterviewSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_interview_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyChallengeCompletionsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_challenge_completions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyChallengeCompletionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_challenge_completions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMockInterviewQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mock_interview_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
