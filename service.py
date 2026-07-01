from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ2YXJzaGFkcjEyMzRAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMDkyMDA3YmMxNGJhNDAwMGIyZWFhOWY5NzBkNjRjYzIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiVmFyc2hhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgzNTE2NTg2LCAiZXhwaXJ5X3RpbWUiOiAxNzgzNTE2NTg2fUbuQgwbx-WkhoHnoRp92V0nK0nmFWJQiY2ddeRsPCl3FbiGflaE5lMhZtecl539iOhhI-wc83lP1QyxFhckgQg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f654c27d445846abaac1ef69bf853ede",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KCMNxMYcy82Dhu8cizDCO5dle1tI7w-gGR1mluxaWRk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.Notes)

    notes_all = query.all()
    notes_all = (
        [new_data.to_dict() for new_data in notes_all] if notes_all else notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_all": notes_all},
    }
    return res


async def get_question_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionTopics)
    query = query.filter(and_(models.QuestionTopics.id == id))

    question_topics_one = query.first()

    question_topics_one = (
        (
            question_topics_one.to_dict()
            if hasattr(question_topics_one, "to_dict")
            else vars(question_topics_one)
        )
        if question_topics_one
        else question_topics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_topics_one": question_topics_one},
    }
    return res


async def get_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.Questions)

    questions_all = query.all()
    questions_all = (
        [new_data.to_dict() for new_data in questions_all]
        if questions_all
        else questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_all": questions_all},
    }
    return res


async def get_question_topics(
    request: Request,
    db: Session,
):

    query = db.query(models.QuestionTopics)

    question_topics_all = query.all()
    question_topics_all = (
        [new_data.to_dict() for new_data in question_topics_all]
        if question_topics_all
        else question_topics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_topics_all": question_topics_all},
    }
    return res


async def post_question_topics(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestionTopics,
):
    question_id: Union[int, float] = raw_data.question_id
    topic_id: Union[int, float] = raw_data.topic_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "topic_id": topic_id,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
    }
    new_question_topics = models.QuestionTopics(**record_to_be_added)
    db.add(new_question_topics)
    db.commit()
    db.refresh(new_question_topics)
    question_topics_inserted_record = new_question_topics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_topics_inserted_record": question_topics_inserted_record},
    }
    return res


async def put_question_topics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionTopicsId,
):
    id: str = raw_data.id
    question_id: Union[int, float] = raw_data.question_id
    topic_id: Union[int, float] = raw_data.topic_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.QuestionTopics)
    query = query.filter(and_(models.QuestionTopics.id == id))
    question_topics_edited_record = query.first()

    if question_topics_edited_record:
        for key, value in {
            "id": id,
            "topic_id": topic_id,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(question_topics_edited_record, key, value)

        db.commit()

        db.refresh(question_topics_edited_record)

        question_topics_edited_record = (
            question_topics_edited_record.to_dict()
            if hasattr(question_topics_edited_record, "to_dict")
            else vars(question_topics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_topics_edited_record": question_topics_edited_record},
    }
    return res


async def delete_question_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuestionTopics)
    query = query.filter(and_(models.QuestionTopics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        question_topics_deleted = record_to_delete.to_dict()
    else:
        question_topics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"question_topics_deleted": question_topics_deleted},
    }
    return res


async def get_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    questions_one = query.first()

    questions_one = (
        (
            questions_one.to_dict()
            if hasattr(questions_one, "to_dict")
            else vars(questions_one)
        )
        if questions_one
        else questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_one": questions_one},
    }
    return res


async def get_daily_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyChallenges)

    daily_challenges_all = query.all()
    daily_challenges_all = (
        [new_data.to_dict() for new_data in daily_challenges_all]
        if daily_challenges_all
        else daily_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_all": daily_challenges_all},
    }
    return res


async def post_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuestions,
):
    title: str = raw_data.title
    slug: str = raw_data.slug
    description: str = raw_data.description
    difficulty: str = raw_data.difficulty
    leetcode_url: str = raw_data.leetcode_url
    is_premium: Union[int, float] = raw_data.is_premium
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "title": title,
        "difficulty": difficulty,
        "is_premium": is_premium,
        "description": description,
        "leetcode_url": leetcode_url,
        "created_at_dt": created_at_dt,
    }
    new_questions = models.Questions(**record_to_be_added)
    db.add(new_questions)
    db.commit()
    db.refresh(new_questions)
    questions_inserted_record = new_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_inserted_record": questions_inserted_record},
    }
    return res


async def get_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    daily_challenges_one = query.first()

    daily_challenges_one = (
        (
            daily_challenges_one.to_dict()
            if hasattr(daily_challenges_one, "to_dict")
            else vars(daily_challenges_one)
        )
        if daily_challenges_one
        else daily_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_one": daily_challenges_one},
    }
    return res


async def put_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    slug: str = raw_data.slug
    description: str = raw_data.description
    difficulty: str = raw_data.difficulty
    leetcode_url: str = raw_data.leetcode_url
    is_premium: Union[int, float] = raw_data.is_premium
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))
    questions_edited_record = query.first()

    if questions_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "title": title,
            "difficulty": difficulty,
            "is_premium": is_premium,
            "description": description,
            "leetcode_url": leetcode_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(questions_edited_record, key, value)

        db.commit()

        db.refresh(questions_edited_record)

        questions_edited_record = (
            questions_edited_record.to_dict()
            if hasattr(questions_edited_record, "to_dict")
            else vars(questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_edited_record": questions_edited_record},
    }
    return res


async def delete_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Questions)
    query = query.filter(and_(models.Questions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        questions_deleted = record_to_delete.to_dict()
    else:
        questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"questions_deleted": questions_deleted},
    }
    return res


async def post_daily_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyChallenges,
):
    question_id: Union[int, float] = raw_data.question_id
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    xp_reward: Union[int, float] = raw_data.xp_reward
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "xp_reward": xp_reward,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
        "challenge_date_dt": challenge_date_dt,
    }
    new_daily_challenges = models.DailyChallenges(**record_to_be_added)
    db.add(new_daily_challenges)
    db.commit()
    db.refresh(new_daily_challenges)
    daily_challenges_inserted_record = new_daily_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_inserted_record": daily_challenges_inserted_record},
    }
    return res


async def put_daily_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyChallengesId,
):
    id: str = raw_data.id
    question_id: Union[int, float] = raw_data.question_id
    challenge_date_dt: str = convert_to_datetime(raw_data.challenge_date_dt)
    xp_reward: Union[int, float] = raw_data.xp_reward
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))
    daily_challenges_edited_record = query.first()

    if daily_challenges_edited_record:
        for key, value in {
            "id": id,
            "xp_reward": xp_reward,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
            "challenge_date_dt": challenge_date_dt,
        }.items():
            setattr(daily_challenges_edited_record, key, value)

        db.commit()

        db.refresh(daily_challenges_edited_record)

        daily_challenges_edited_record = (
            daily_challenges_edited_record.to_dict()
            if hasattr(daily_challenges_edited_record, "to_dict")
            else vars(daily_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_edited_record": daily_challenges_edited_record},
    }
    return res


async def delete_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_challenges_deleted = record_to_delete.to_dict()
    else:
        daily_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_deleted": daily_challenges_deleted},
    }
    return res


async def get_company_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanyQuestions)

    company_questions_all = query.all()
    company_questions_all = (
        [new_data.to_dict() for new_data in company_questions_all]
        if company_questions_all
        else company_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_all": company_questions_all},
    }
    return res


async def get_company_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))

    company_questions_one = query.first()

    company_questions_one = (
        (
            company_questions_one.to_dict()
            if hasattr(company_questions_one, "to_dict")
            else vars(company_questions_one)
        )
        if company_questions_one
        else company_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_one": company_questions_one},
    }
    return res


async def post_company_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanyQuestions,
):
    company_id: Union[int, float] = raw_data.company_id
    question_id: Union[int, float] = raw_data.question_id
    frequency: Union[int, float] = raw_data.frequency
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "frequency": frequency,
        "company_id": company_id,
        "is_verified": is_verified,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
    }
    new_company_questions = models.CompanyQuestions(**record_to_be_added)
    db.add(new_company_questions)
    db.commit()
    db.refresh(new_company_questions)
    company_questions_inserted_record = new_company_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "company_questions_inserted_record": company_questions_inserted_record
        },
    }
    return res


async def put_company_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanyQuestionsId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    question_id: Union[int, float] = raw_data.question_id
    frequency: Union[int, float] = raw_data.frequency
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))
    company_questions_edited_record = query.first()

    if company_questions_edited_record:
        for key, value in {
            "id": id,
            "frequency": frequency,
            "company_id": company_id,
            "is_verified": is_verified,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(company_questions_edited_record, key, value)

        db.commit()

        db.refresh(company_questions_edited_record)

        company_questions_edited_record = (
            company_questions_edited_record.to_dict()
            if hasattr(company_questions_edited_record, "to_dict")
            else vars(company_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_edited_record": company_questions_edited_record},
    }
    return res


async def delete_company_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyQuestions)
    query = query.filter(and_(models.CompanyQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_questions_deleted = record_to_delete.to_dict()
    else:
        company_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_questions_deleted": company_questions_deleted},
    }
    return res


async def get_companies(
    request: Request,
    db: Session,
):

    query = db.query(models.Companies)

    companies_all = query.all()
    companies_all = (
        [new_data.to_dict() for new_data in companies_all]
        if companies_all
        else companies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_all": companies_all},
    }
    return res


async def get_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    companies_one = query.first()

    companies_one = (
        (
            companies_one.to_dict()
            if hasattr(companies_one, "to_dict")
            else vars(companies_one)
        )
        if companies_one
        else companies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_one": companies_one},
    }
    return res


async def get_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    notes_one = query.first()

    notes_one = (
        (notes_one.to_dict() if hasattr(notes_one, "to_dict") else vars(notes_one))
        if notes_one
        else notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_one": notes_one},
    }
    return res


async def post_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_notes = models.Notes(**record_to_be_added)
    db.add(new_notes)
    db.commit()
    db.refresh(new_notes)
    notes_inserted_record = new_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_inserted_record": notes_inserted_record},
    }
    return res


async def put_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))
    notes_edited_record = query.first()

    if notes_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notes_edited_record, key, value)

        db.commit()

        db.refresh(notes_edited_record)

        notes_edited_record = (
            notes_edited_record.to_dict()
            if hasattr(notes_edited_record, "to_dict")
            else vars(notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_edited_record": notes_edited_record},
    }
    return res


async def delete_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notes)
    query = query.filter(and_(models.Notes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notes_deleted = record_to_delete.to_dict()
    else:
        notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notes_deleted": notes_deleted},
    }
    return res


async def post_companies(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanies,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    logo_url: str = raw_data.logo_url
    description: str = raw_data.description
    website_url: str = raw_data.website_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "logo_url": logo_url,
        "description": description,
        "website_url": website_url,
        "created_at_dt": created_at_dt,
    }
    new_companies = models.Companies(**record_to_be_added)
    db.add(new_companies)
    db.commit()
    db.refresh(new_companies)
    companies_inserted_record = new_companies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_inserted_record": companies_inserted_record},
    }
    return res


async def put_companies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompaniesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    logo_url: str = raw_data.logo_url
    description: str = raw_data.description
    website_url: str = raw_data.website_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))
    companies_edited_record = query.first()

    if companies_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "logo_url": logo_url,
            "description": description,
            "website_url": website_url,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(companies_edited_record, key, value)

        db.commit()

        db.refresh(companies_edited_record)

        companies_edited_record = (
            companies_edited_record.to_dict()
            if hasattr(companies_edited_record, "to_dict")
            else vars(companies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_edited_record": companies_edited_record},
    }
    return res


async def delete_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        companies_deleted = record_to_delete.to_dict()
    else:
        companies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_deleted": companies_deleted},
    }
    return res


async def get_topics(
    request: Request,
    db: Session,
):

    query = db.query(models.Topics)

    topics_all = query.all()
    topics_all = (
        [new_data.to_dict() for new_data in topics_all] if topics_all else topics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topics_all": topics_all},
    }
    return res


async def get_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Topics)
    query = query.filter(and_(models.Topics.id == id))

    topics_one = query.first()

    topics_one = (
        (topics_one.to_dict() if hasattr(topics_one, "to_dict") else vars(topics_one))
        if topics_one
        else topics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topics_one": topics_one},
    }
    return res


async def post_topics(
    request: Request,
    db: Session,
    raw_data: schemas.PostTopics,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    color: str = raw_data.color
    icon: str = raw_data.icon
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "name": name,
        "slug": slug,
        "color": color,
        "created_at_dt": created_at_dt,
    }
    new_topics = models.Topics(**record_to_be_added)
    db.add(new_topics)
    db.commit()
    db.refresh(new_topics)
    topics_inserted_record = new_topics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topics_inserted_record": topics_inserted_record},
    }
    return res


async def put_topics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTopicsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    color: str = raw_data.color
    icon: str = raw_data.icon
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Topics)
    query = query.filter(and_(models.Topics.id == id))
    topics_edited_record = query.first()

    if topics_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "slug": slug,
            "color": color,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(topics_edited_record, key, value)

        db.commit()

        db.refresh(topics_edited_record)

        topics_edited_record = (
            topics_edited_record.to_dict()
            if hasattr(topics_edited_record, "to_dict")
            else vars(topics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topics_edited_record": topics_edited_record},
    }
    return res


async def delete_topics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Topics)
    query = query.filter(and_(models.Topics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        topics_deleted = record_to_delete.to_dict()
    else:
        topics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"topics_deleted": topics_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KCMNxMYcy82Dhu8cizDCO5dle1tI7w-gGR1mluxaWRk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    user_id: Union[int, float] = raw_data.user_id
    achievement_code: str = raw_data.achievement_code
    title: str = raw_data.title
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "icon_url": icon_url,
        "description": description,
        "created_at_dt": created_at_dt,
        "unlocked_at_dt": unlocked_at_dt,
        "achievement_code": achievement_code,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    achievement_code: str = raw_data.achievement_code
    title: str = raw_data.title
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "icon_url": icon_url,
            "description": description,
            "created_at_dt": created_at_dt,
            "unlocked_at_dt": unlocked_at_dt,
            "achievement_code": achievement_code,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def get_user_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProgress)

    user_progress_all = query.all()
    user_progress_all = (
        [new_data.to_dict() for new_data in user_progress_all]
        if user_progress_all
        else user_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_all": user_progress_all},
    }
    return res


async def get_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    user_progress_one = query.first()

    user_progress_one = (
        (
            user_progress_one.to_dict()
            if hasattr(user_progress_one, "to_dict")
            else vars(user_progress_one)
        )
        if user_progress_one
        else user_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_one": user_progress_one},
    }
    return res


async def post_user_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProgress,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    status: str = raw_data.status
    solved_at_dt: str = convert_to_datetime(raw_data.solved_at_dt)
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "question_id": question_id,
        "solved_at_dt": solved_at_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "time_spent_seconds": time_spent_seconds,
    }
    new_user_progress = models.UserProgress(**record_to_be_added)
    db.add(new_user_progress)
    db.commit()
    db.refresh(new_user_progress)
    user_progress_inserted_record = new_user_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_inserted_record": user_progress_inserted_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def put_user_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProgressId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    status: str = raw_data.status
    solved_at_dt: str = convert_to_datetime(raw_data.solved_at_dt)
    time_spent_seconds: Union[int, float] = raw_data.time_spent_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))
    user_progress_edited_record = query.first()

    if user_progress_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "question_id": question_id,
            "solved_at_dt": solved_at_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "time_spent_seconds": time_spent_seconds,
        }.items():
            setattr(user_progress_edited_record, key, value)

        db.commit()

        db.refresh(user_progress_edited_record)

        user_progress_edited_record = (
            user_progress_edited_record.to_dict()
            if hasattr(user_progress_edited_record, "to_dict")
            else vars(user_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_edited_record": user_progress_edited_record},
    }
    return res


async def delete_user_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProgress)
    query = query.filter(and_(models.UserProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_progress_deleted = record_to_delete.to_dict()
    else:
        user_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_progress_deleted": user_progress_deleted},
    }
    return res


async def get_favorites(
    request: Request,
    db: Session,
):

    query = db.query(models.Favorites)

    favorites_all = query.all()
    favorites_all = (
        [new_data.to_dict() for new_data in favorites_all]
        if favorites_all
        else favorites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_all": favorites_all},
    }
    return res


async def get_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    favorites_one = query.first()

    favorites_one = (
        (
            favorites_one.to_dict()
            if hasattr(favorites_one, "to_dict")
            else vars(favorites_one)
        )
        if favorites_one
        else favorites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_one": favorites_one},
    }
    return res


async def get_mock_interview_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.MockInterviewQuestions)

    mock_interview_questions_all = query.all()
    mock_interview_questions_all = (
        [new_data.to_dict() for new_data in mock_interview_questions_all]
        if mock_interview_questions_all
        else mock_interview_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_questions_all": mock_interview_questions_all},
    }
    return res


async def post_favorites(
    request: Request,
    db: Session,
    raw_data: schemas.PostFavorites,
):
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
    }
    new_favorites = models.Favorites(**record_to_be_added)
    db.add(new_favorites)
    db.commit()
    db.refresh(new_favorites)
    favorites_inserted_record = new_favorites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_inserted_record": favorites_inserted_record},
    }
    return res


async def put_favorites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFavoritesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    question_id: Union[int, float] = raw_data.question_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))
    favorites_edited_record = query.first()

    if favorites_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(favorites_edited_record, key, value)

        db.commit()

        db.refresh(favorites_edited_record)

        favorites_edited_record = (
            favorites_edited_record.to_dict()
            if hasattr(favorites_edited_record, "to_dict")
            else vars(favorites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_edited_record": favorites_edited_record},
    }
    return res


async def delete_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        favorites_deleted = record_to_delete.to_dict()
    else:
        favorites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_deleted": favorites_deleted},
    }
    return res


async def get_mock_interview_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewQuestions)
    query = query.filter(and_(models.MockInterviewQuestions.id == id))

    mock_interview_questions_one = query.first()

    mock_interview_questions_one = (
        (
            mock_interview_questions_one.to_dict()
            if hasattr(mock_interview_questions_one, "to_dict")
            else vars(mock_interview_questions_one)
        )
        if mock_interview_questions_one
        else mock_interview_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_questions_one": mock_interview_questions_one},
    }
    return res


async def get_daily_challenge_completions(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyChallengeCompletions)

    daily_challenge_completions_all = query.all()
    daily_challenge_completions_all = (
        [new_data.to_dict() for new_data in daily_challenge_completions_all]
        if daily_challenge_completions_all
        else daily_challenge_completions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenge_completions_all": daily_challenge_completions_all},
    }
    return res


async def get_mock_interview_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.MockInterviewSessions)

    mock_interview_sessions_all = query.all()
    mock_interview_sessions_all = (
        [new_data.to_dict() for new_data in mock_interview_sessions_all]
        if mock_interview_sessions_all
        else mock_interview_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_all": mock_interview_sessions_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    mock_interview_sessions_one = query.first()

    mock_interview_sessions_one = (
        (
            mock_interview_sessions_one.to_dict()
            if hasattr(mock_interview_sessions_one, "to_dict")
            else vars(mock_interview_sessions_one)
        )
        if mock_interview_sessions_one
        else mock_interview_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_one": mock_interview_sessions_one},
    }
    return res


async def post_mock_interview_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockInterviewSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    company_id: Union[int, float] = raw_data.company_id
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    score: Union[int, float] = raw_data.score
    feedback_text: str = raw_data.feedback_text
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "user_id": user_id,
        "company_id": company_id,
        "created_at_dt": created_at_dt,
        "feedback_text": feedback_text,
        "started_at_dt": started_at_dt,
        "completed_at_dt": completed_at_dt,
        "duration_minutes": duration_minutes,
    }
    new_mock_interview_sessions = models.MockInterviewSessions(**record_to_be_added)
    db.add(new_mock_interview_sessions)
    db.commit()
    db.refresh(new_mock_interview_sessions)
    mock_interview_sessions_inserted_record = new_mock_interview_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_inserted_record": mock_interview_sessions_inserted_record
        },
    }
    return res


async def put_mock_interview_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockInterviewSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    company_id: Union[int, float] = raw_data.company_id
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    score: Union[int, float] = raw_data.score
    feedback_text: str = raw_data.feedback_text
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))
    mock_interview_sessions_edited_record = query.first()

    if mock_interview_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "user_id": user_id,
            "company_id": company_id,
            "created_at_dt": created_at_dt,
            "feedback_text": feedback_text,
            "started_at_dt": started_at_dt,
            "completed_at_dt": completed_at_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(mock_interview_sessions_edited_record, key, value)

        db.commit()

        db.refresh(mock_interview_sessions_edited_record)

        mock_interview_sessions_edited_record = (
            mock_interview_sessions_edited_record.to_dict()
            if hasattr(mock_interview_sessions_edited_record, "to_dict")
            else vars(mock_interview_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_sessions_edited_record": mock_interview_sessions_edited_record
        },
    }
    return res


async def delete_mock_interview_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewSessions)
    query = query.filter(and_(models.MockInterviewSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_interview_sessions_deleted = record_to_delete.to_dict()
    else:
        mock_interview_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_sessions_deleted": mock_interview_sessions_deleted},
    }
    return res


async def get_daily_challenge_completions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallengeCompletions)
    query = query.filter(and_(models.DailyChallengeCompletions.id == id))

    daily_challenge_completions_one = query.first()

    daily_challenge_completions_one = (
        (
            daily_challenge_completions_one.to_dict()
            if hasattr(daily_challenge_completions_one, "to_dict")
            else vars(daily_challenge_completions_one)
        )
        if daily_challenge_completions_one
        else daily_challenge_completions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenge_completions_one": daily_challenge_completions_one},
    }
    return res


async def post_daily_challenge_completions(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyChallengeCompletions,
):
    user_id: Union[int, float] = raw_data.user_id
    daily_challenge_id: Union[int, float] = raw_data.daily_challenge_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "completed_at_dt": completed_at_dt,
        "daily_challenge_id": daily_challenge_id,
    }
    new_daily_challenge_completions = models.DailyChallengeCompletions(
        **record_to_be_added
    )
    db.add(new_daily_challenge_completions)
    db.commit()
    db.refresh(new_daily_challenge_completions)
    daily_challenge_completions_inserted_record = (
        new_daily_challenge_completions.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_challenge_completions_inserted_record": daily_challenge_completions_inserted_record
        },
    }
    return res


async def put_daily_challenge_completions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyChallengeCompletionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    daily_challenge_id: Union[int, float] = raw_data.daily_challenge_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.DailyChallengeCompletions)
    query = query.filter(and_(models.DailyChallengeCompletions.id == id))
    daily_challenge_completions_edited_record = query.first()

    if daily_challenge_completions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "completed_at_dt": completed_at_dt,
            "daily_challenge_id": daily_challenge_id,
        }.items():
            setattr(daily_challenge_completions_edited_record, key, value)

        db.commit()

        db.refresh(daily_challenge_completions_edited_record)

        daily_challenge_completions_edited_record = (
            daily_challenge_completions_edited_record.to_dict()
            if hasattr(daily_challenge_completions_edited_record, "to_dict")
            else vars(daily_challenge_completions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_challenge_completions_edited_record": daily_challenge_completions_edited_record
        },
    }
    return res


async def delete_daily_challenge_completions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallengeCompletions)
    query = query.filter(and_(models.DailyChallengeCompletions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_challenge_completions_deleted = record_to_delete.to_dict()
    else:
        daily_challenge_completions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_challenge_completions_deleted": daily_challenge_completions_deleted
        },
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    xp_total: Union[int, float] = raw_data.xp_total
    level: Union[int, float] = raw_data.level
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    target_company_id: Union[int, float] = raw_data.target_company_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "level": level,
        "user_id": user_id,
        "xp_total": xp_total,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "target_company_id": target_company_id,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    xp_total: Union[int, float] = raw_data.xp_total
    level: Union[int, float] = raw_data.level
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    target_company_id: Union[int, float] = raw_data.target_company_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "level": level,
            "user_id": user_id,
            "xp_total": xp_total,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "target_company_id": target_company_id,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_mock_interview_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMockInterviewQuestions,
):
    mock_session_id: Union[int, float] = raw_data.mock_session_id
    question_id: Union[int, float] = raw_data.question_id
    question_order: Union[int, float] = raw_data.question_order
    user_answer: str = raw_data.user_answer
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "question_id": question_id,
        "user_answer": user_answer,
        "created_at_dt": created_at_dt,
        "question_order": question_order,
        "mock_session_id": mock_session_id,
    }
    new_mock_interview_questions = models.MockInterviewQuestions(**record_to_be_added)
    db.add(new_mock_interview_questions)
    db.commit()
    db.refresh(new_mock_interview_questions)
    mock_interview_questions_inserted_record = new_mock_interview_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_questions_inserted_record": mock_interview_questions_inserted_record
        },
    }
    return res


async def put_mock_interview_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMockInterviewQuestionsId,
):
    id: str = raw_data.id
    mock_session_id: Union[int, float] = raw_data.mock_session_id
    question_id: Union[int, float] = raw_data.question_id
    question_order: Union[int, float] = raw_data.question_order
    user_answer: str = raw_data.user_answer
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MockInterviewQuestions)
    query = query.filter(and_(models.MockInterviewQuestions.id == id))
    mock_interview_questions_edited_record = query.first()

    if mock_interview_questions_edited_record:
        for key, value in {
            "id": id,
            "question_id": question_id,
            "user_answer": user_answer,
            "created_at_dt": created_at_dt,
            "question_order": question_order,
            "mock_session_id": mock_session_id,
        }.items():
            setattr(mock_interview_questions_edited_record, key, value)

        db.commit()

        db.refresh(mock_interview_questions_edited_record)

        mock_interview_questions_edited_record = (
            mock_interview_questions_edited_record.to_dict()
            if hasattr(mock_interview_questions_edited_record, "to_dict")
            else vars(mock_interview_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "mock_interview_questions_edited_record": mock_interview_questions_edited_record
        },
    }
    return res


async def delete_mock_interview_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MockInterviewQuestions)
    query = query.filter(and_(models.MockInterviewQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mock_interview_questions_deleted = record_to_delete.to_dict()
    else:
        mock_interview_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mock_interview_questions_deleted": mock_interview_questions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """KCMNxMYcy82Dhu8cizDCO5dle1tI7w-gGR1mluxaWRk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
