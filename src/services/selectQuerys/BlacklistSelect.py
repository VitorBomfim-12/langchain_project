from src.services.DbSetup import DataBaseCon as DBC
import pymysql
from langchain.tools import tool



@tool
def blacklistQuery(storeID:int)->bool:
    """Essa função retorna um relatório, caso o estabelecimento
    esteja na blacklist, retorna um relatório com a classificação de risco e a razão da inserção do estabelecimento na blacklist
    ,caso contrário, retorna um texto negando a existência do estabelecimento na blacklist."""
    try:
        con = DBC.db_connect()
        with con.cursor() as cur:
            sql = 'SELECT * FROM blacklist WHERE id = %s'
            cur.execute(sql,storeID)
            Response = cur.fetchone()
            if Response['is_blocked'] == True:
                return f"""Relatório encontrado\n
                        {Response}"""
            return f'O estabelecimento de ID:{storeID} não está na blacklist.'
        
    except pymysql.MySQLError as e:
        print(f"Erro :{e}")
        return False
    
