from pydantic import BaseModel, field_validator, Field
from datetime import date,datetime
from src.services.ageVerify import isOver18 

class OwnerDTO(BaseModel):
    name:str = Field(default=None,description="Nome do propietário",strip_whitespace=True)
    cpf:str = Field(default=None,description="CPF do propietário",strip_whitespace=True)
    birthday : date = Field(default=None,description="Data de nascimento.")


    @field_validator("name")
    @classmethod
    def validate_cnpj(cls,v:str)->str:
        
        if not v or not v.strip():
            raise ValueError("Nome invalido.")
        
        return v
    
    @field_validator("birthday")
    @classmethod
    def validate_birthday(cls,v:date)->date:
       if not isOver18(v):
        raise ValueError("Idade inválida.")
       
       return v