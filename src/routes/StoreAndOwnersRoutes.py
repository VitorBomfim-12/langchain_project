from fastapi import APIRouter,HTTPException,status
from src.schemas.requestDTOs.OwnerDTO import OwnerDTO
from src.schemas.requestDTOs.StoreDTO import StoreDTO
from src.schemas.requestDTOs.StoreAndOwnersDTO import StoreAndOwnersDTO
from src.schemas.requestDTOs.StoreAnalysisDTO import StoreAnalyzeInfo
from src.schemas.requestDTOs.AnalyzeOwnerDTO import AnalyzeOwnerDTO
from src.schemas.requestDTOs.cardIdDTO import CardIdDTO
from src.services.insertQuerys.InsertOwner import insertOwner
from src.services.insertQuerys.InsertStore import insertStore
from src.services.insertQuerys.InsertStoreAndOwners import insertStoreAndOwners
from src.services.selectQuerys.SelectTransactionByDate import selectTransaction
from src.services.selectQuerys.ChargebackPercent import selectChargebackPercent
from src.services.selectQuerys.SelectValueByCPF import selectValueByCPF
from src.services.selectQuerys.SelectStoreByCPF import selectStoreAndOwner
from src.services.selectQuerys.SelectAVGValue import getAVGValue
from src.agents.Agent import create_caronte_agent
from src.agents.Prompts import store_analysis_prompt, owner_analysis_prompt
from src.schemas.responseDTOs.AgentResponse import agentResponse

store_and_owner_router = APIRouter(prefix="/clients",tags=["store and owners"])

@store_and_owner_router.post("/insert-owner")
def insertOwnerRoute(payload : OwnerDTO):
    response = insertOwner(payload)
    
    if response == "Erro no banco de dados.":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail= f"Erro interno ao acessar o banco de dados."         
        )
    return {"status":"sucesso."}

@store_and_owner_router.post("/insert-store")
def insertStoreRoute(payload: StoreDTO):
    response = insertStore(payload)

    if response == "Erro no banco de dados.":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail= f"Erro interno ao acessar o banco de dados."         
        )
    return {"status":"sucesso."}


@store_and_owner_router.post("/insert-store-owner")
def insertStoreOwnerRoute(payload : StoreAndOwnersDTO):
    response = insertStoreAndOwners(payload)
    if response == "Estabelecimento inativo.":
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                 detail= f"Estabelecimento inativo ou inexistente."
                 )
    elif response == "Erro no banco de dados":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail= f"Erro interno ao acessar o banco de dados."         
        )
    else:
        return {"status":"sucesso."}
        
 
@store_and_owner_router.post("/analyze-store")
def analyzeStore(payload : StoreAnalyzeInfo):
    print(payload)
    inputs = f"""
          'storeID:'{payload.storeID},
          'reason:' {payload.reason},
          'period:' {payload.period}"""
    try:
        tools =[getAVGValue,selectChargebackPercent,selectTransaction]
        agent = create_caronte_agent(store_analysis_prompt,agentResponse,tools)
        result = agent.invoke({"messages":[{"role":"user",
                                            "content":inputs}]})
        print (result)
        return {"status":"Sucesso.",
                "resultado da analise":result["structured_response"]}
        
    except Exception as e:
        print (e)
        return {"status":f"erro{e}"}
    

@store_and_owner_router.post("/analyze-owner")
def analyzeOwner(payload:AnalyzeOwnerDTO):
    try:
        inputs = f"""
         'cpf':{payload.cpf},
         'storeIDs': {payload.storeIDs}, 
         'reason': {payload.reason},
         'period': {payload.period}
           """
        
        tools =[selectStoreAndOwner,selectValueByCPF,selectTransaction]
        agent = create_caronte_agent(owner_analysis_prompt,agentResponse,tools)
        result = agent.invoke({"messages":[{"role":"user",
                                           "content":inputs}]})
        print (result)
        return {"status":"Sucesso.",
               "resultado da analise":result["structured_response"]}
       
    except Exception as e:
        return {"status":f"erro{e}"}
        
@store_and_owner_router.post
def analyzeCard(payload:CardIdDTO):
    
    try:
        inputs = f"""
                'storeID:'{payload.cardId},
                'period:' {payload.period},
                'reason:' {payload.reason}
                 """
        
    except Exception as e:
        pass
    pass
