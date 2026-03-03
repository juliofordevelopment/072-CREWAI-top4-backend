from typing import List
from fastapi import APIRouter, HTTPException, status
import schemas
import crud
from crewai_crew import run_analysis


router = APIRouter(
    prefix="/analyses"
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_analysis(request: schemas.AnalysisRequest):
    """Run a new CrewAI analysis for a company and save the results."""

    # Step 1: Run the CrewAI crew
    result = run_analysis(request.company)

    # Step 2: Save to the in-memory fake database
    analysis = crud.create_analysis(result)

    # Step 3: Return the result
    return analysis


@router.get("", response_model=List[schemas.AnalysisResponse])
def get_analyses():
    """Get all past analyses."""
    return crud.read_analyses()


@router.get("/{id}")
def get_analysis_by_id(id: int):
    """Get a specific analysis by its ID."""
    analysis = crud.read_analysis(id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_analysis(id: int):
    """Delete an analysis by its ID."""
    result = crud.delete_analysis(id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
