from pydantic import BaseModel

class CardIdDTO(BaseModel):
    cardId:int
    period:list
    reason:str 