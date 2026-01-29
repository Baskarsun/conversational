from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime, date

# --- Base Models (for nesting in Customer 360) ---

class CustomerAddressBase(BaseModel):
    AddressType: Optional[str] = None
    Address: Optional[str] = None
    City: Optional[str] = None
    Country: Optional[str] = None
    class Config:
        from_attributes = True

class CustomerContactBase(BaseModel):
    ContactType: Optional[str] = None
    ContactValue: Optional[str] = None
    class Config:
        from_attributes = True

class AccountBase(BaseModel):
    AccountID: str
    AccountType: Optional[str] = None
    AccountBalance: Optional[float] = None
    AccountStatus: Optional[str] = None
    class Config:
        from_attributes = True

class ScreeningResultBase(BaseModel):
    ScreeningType: Optional[str] = None
    ScreeningDate: Optional[date] = None
    Result: Optional[str] = None
    MatchDetails: Optional[str] = None
    class Config:
        from_attributes = True

class RiskAssessmentBase(BaseModel):
    AssessmentDate: Optional[date] = None
    OverallRiskScore: Optional[int] = None
    RiskCategory: Optional[str] = None
    RiskFactors: Optional[str] = None
    class Config:
        from_attributes = True

# --- Main API Response Models ---

class Customer360Response(BaseModel):
    """The complete Customer 360 Profile"""
    CustomerID: str
    FirstName: Optional[str] = None
    LastName: Optional[str] = None
    DOB: Optional[date] = None
    Occupation: Optional[str] = None
    AnnualIncome: Optional[float] = None
    SourceOfFund: Optional[str] = None
    KYCRating: Optional[str] = None
    KYCStatus: Optional[str] = None
    
    # Nested lists from our JOINs
    addresses: List[CustomerAddressBase] = []
    contacts: List[CustomerContactBase] = []
    accounts: List[AccountBase] = []
    risk_assessments: List[RiskAssessmentBase] = []
    screening_results: List[ScreeningResultBase] = []
    class Config:
        from_attributes = True

class Alert(BaseModel):
    AlertID: str
    CaseID: str  # <-- This is the fix we made earlier
    CustomerID: str
    AccountID: Optional[str] = None
    RuleID: Optional[str] = None
    AlertStatus: str
    RiskScore: Optional[int] = None
    AlertTimestamp: datetime
    class Config:
        from_attributes = True

class AlertRule(BaseModel):
    RuleID: str
    RuleName: str
    Description: Optional[str] = None
    Severity: Optional[str] = None
    Category: Optional[str] = None
    class Config:
        from_attributes = True

class Transaction(BaseModel):
    TransactionID: str
    OriginatingAccountID: Optional[str] = None
    BeneficiaryAccountID: Optional[str] = None
    CounterpartyID: Optional[str] = None
    Timestamp: datetime
    Amount: float
    Currency: str
    TransactionType: Optional[str] = None
    Narrative: Optional[str] = None
    class Config:
        from_attributes = True

class CaseActivity(BaseModel):
    ActivityID: int
    CaseID: str
    AnalystID: Optional[str] = None
    ActionTimestamp: datetime
    ActionTaken: str
    Notes: Optional[str] = None
    class Config:
        from_attributes = True

class Case(BaseModel):
    CaseID: str
    AlertID: str
    AnalystID: Optional[str] = None
    CaseStatus: str
    CreationDate: date
    SAR_Number: Optional[str] = None
    class Config:
        from_attributes = True

# --- API "Write" Body Models ---

class CaseActivityCreate(BaseModel):
    """Model for POSTing a new note to a case"""
    analyst_id: str = Field("A003", description="The Analyst ID (A003 for AI)")
    action_taken: str = Field(..., example="Investigation")
    notes: str = Field(..., example="AI Summary: This is a false positive.")

class CaseStatusUpdate(BaseModel):
    """Model for PUTing a new status to close/escalate a case"""
    analyst_id: str = Field("A003", description="The Analyst ID (A003 for AI)")
    status: str = Field(..., example="Closed - False Positive")
    resolution_summary: str = Field(..., example="Auto-closed by AI.")
    
class CaseAssignmentUpdate(BaseModel):
    """Model for PUTing a new analyst on a case"""
    assigning_analyst_id: str = Field("A003", description="The Analyst ID (A003 for AI)")
    new_analyst_id: str = Field(..., example="A001")
class Counterparty(BaseModel):
    """Model for the Counterparty table record."""
    CounterpartyID: str
    Name: Optional[str] = None
    AccountNumber: Optional[str] = None
    BankName: Optional[str] = None
    BankCountry: Optional[str] = None
    class Config:
        from_attributes = True