from collections.abc import Sequence
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.application.schemas import CandidateCreate, VacancyCreate, VacancyUpdate
from app.domain.patterns.observer import notification_subject
from app.domain.patterns.state import DomainStateError, get_candidate_state
from app.infrastructure.models import Candidate, Vacancy
from app.infrastructure.repositories import (
    CandidateRepository,
    DepartmentRepository,
    PositionRepository,
    VacancyRepository,
)


class RecruitmentService:
    def __init__(self, db: Session) -> None:
        self.vacancies = VacancyRepository(db)
        self.candidates = CandidateRepository(db)
        self.departments = DepartmentRepository(db)
        self.positions = PositionRepository(db)

    def list_vacancies(self, only_open: bool = False) -> Sequence[Vacancy]:
        if only_open:
            return self.vacancies.list_open()
        return self.vacancies.list_all()

    def create_vacancy(self, payload: VacancyCreate) -> Vacancy:
        if not self.departments.get_by_id(payload.department_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        if not self.positions.get_by_id(payload.position_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found")

        vacancy = self.vacancies.add(Vacancy(**payload.model_dump()))
        notification_subject.notify(
            "VACANCY_CREATED",
            {"message": f"New vacancy opened: {vacancy.title}"},
        )
        return vacancy

    def update_vacancy(self, vacancy_id: int, payload: VacancyUpdate) -> Vacancy:
        vacancy = self.vacancies.get_by_id(vacancy_id)
        if not vacancy:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vacancy not found")
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(vacancy, key, value)
        return self.vacancies.update(vacancy)

    def list_candidates(self, vacancy_id: int) -> Sequence[Candidate]:
        if not self.vacancies.get_by_id(vacancy_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vacancy not found")
        return self.candidates.list_by_vacancy(vacancy_id)

    def add_candidate(self, payload: CandidateCreate) -> Candidate:
        vacancy = self.vacancies.get_by_id(payload.vacancy_id)
        if not vacancy or not vacancy.is_open:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Vacancy is closed or missing")

        candidate = self.candidates.add(Candidate(**payload.model_dump()))
        notification_subject.notify(
            "CANDIDATE_APPLIED",
            {"message": f"Candidate {candidate.full_name} applied for {vacancy.title}"},
        )
        return candidate

    def advance_candidate(self, candidate_id: int) -> Candidate:
        candidate = self.candidates.get_by_id(candidate_id)
        if not candidate:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")

        state = get_candidate_state(candidate.stage)
        try:
            state.advance(candidate)
        except DomainStateError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        updated = self.candidates.update(candidate)
        notification_subject.notify(
            "CANDIDATE_STAGE_CHANGED",
            {"message": f"Candidate {updated.full_name} moved to stage {updated.stage.value}"},
        )
        return updated

    def reject_candidate(self, candidate_id: int) -> Candidate:
        candidate = self.candidates.get_by_id(candidate_id)
        if not candidate:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")

        state = get_candidate_state(candidate.stage)
        try:
            state.reject(candidate)
        except DomainStateError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        updated = self.candidates.update(candidate)
        notification_subject.notify(
            "CANDIDATE_REJECTED",
            {"message": f"Candidate {updated.full_name} was rejected"},
        )
        return updated
