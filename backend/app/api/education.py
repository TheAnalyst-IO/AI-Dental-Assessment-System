"""Simulated virtual dental case and educational treatment-information endpoints."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import TreatmentInformation, VirtualDentalCase
from app.schemas import TreatmentInformationRead, VirtualDentalCaseRead

router = APIRouter()


@router.get("/virtual-cases", response_model=List[VirtualDentalCaseRead])
def list_virtual_cases(db: Session = Depends(get_db)) -> List[VirtualDentalCase]:
    return db.query(VirtualDentalCase).order_by(VirtualDentalCase.id.asc()).all()


@router.get("/virtual-cases/{case_id}", response_model=VirtualDentalCaseRead)
def get_virtual_case(case_id: int, db: Session = Depends(get_db)) -> VirtualDentalCase:
    item = db.query(VirtualDentalCase).filter(VirtualDentalCase.id == case_id).first()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Virtual dental case not found.")
    return item


@router.get("/treatment-info", response_model=List[TreatmentInformationRead])
def list_treatment_info(db: Session = Depends(get_db)) -> List[TreatmentInformation]:
    return db.query(TreatmentInformation).order_by(TreatmentInformation.id.asc()).all()


@router.get("/treatment-info/{condition_key}", response_model=TreatmentInformationRead)
def get_treatment_info(condition_key: str, db: Session = Depends(get_db)) -> TreatmentInformation:
    item = (
        db.query(TreatmentInformation)
        .filter(TreatmentInformation.condition_key == condition_key)
        .first()
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Educational treatment information for '{condition_key}' not found.",
        )
    return item
