from pydantic import BaseModel, field_validator, Field
from datetime import date,datetime
from src.services.ageVerify import isOver18 

class AnalyzeOwnerDTO(BaseModel):
    cpf:str = Field(default=None,description="CPF do propietário",strip_whitespace=True)
    period:list = Field(description="Período para análise.")
    storeIDs:list = Field(description='IDs da(s) loja(s) do propietário')
    reason:str = Field(description="Razão da análise requisitada.")

   

