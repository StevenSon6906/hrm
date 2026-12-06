from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.application.recruitment_service import RecruitmentService
from app.application.schemas import (
    CandidateCreate,
    CandidateResponse,
    VacancyCreate,
    VacancyResponse,
    VacancyUpdate,
)
from app.domain.enums import RoleName
from app.infrastructure.database import get_db
from app.infrastructure.models import User
from app.infrastructure.security import get_current_user, require_roles

router = APIRouter(prefix="/api/recruitment", tags=["Recruitment"])
hr_or_admin = Depends(require_roles(RoleName.HR, RoleName.ADMIN))


@router.get("/vacancies", response_model=list[VacancyResponse])
def list_vacancies(
    only_open: bool = False,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return RecruitmentService(db).list_vacancies(only_open)


@router.post("/vacancies", response_model=VacancyResponse, status_code=status.HTTP_201_CREATED)
def create_vacancy(payload: VacancyCreate, db: Session = Depends(get_db), _: User = hr_or_admin):
    return RecruitmentService(db).create_vacancy(payload)


@router.patch("/vacancies/{vacancy_id}", response_model=VacancyResponse)
def update_vacancy(
    vacancy_id: int,
    payload: VacancyUpdate,
    db: Session = Depends(get_db),
    _: User = hr_or_admin,
):
    return RecruitmentService(db).update_vacancy(vacancy_id, payload)


@router.get("/vacancies/{vacancy_id}/candidates", response_model=list[CandidateResponse])
def list_candidates(vacancy_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return RecruitmentService(db).list_candidates(vacancy_id)


@router.post("/candidates", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
def add_candidate(payload: CandidateCreate, db: Session = Depends(get_db), _: User = hr_or_admin):
    return RecruitmentService(db).add_candidate(payload)


@router.post("/candidates/{candidate_id}/advance", response_model=CandidateResponse)
def advance_candidate(candidate_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return RecruitmentService(db).advance_candidate(candidate_id)


@router.post("/candidates/{candidate_id}/reject", response_model=CandidateResponse)
def reject_candidate(candidate_id: int, db: Session = Depends(get_db), _: User = hr_or_admin):
    return RecruitmentService(db).reject_candidate(candidate_id)
