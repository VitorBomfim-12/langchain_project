from src.services.DbSetup import DataBaseCon as DBC
from src.schemas.requestDTOs.cardIdDTO import CardIdDTO
import pymysql
from datetime import datetime,time


def findTransactionByCardId(cardId: str, initialDate:datetime, finalDate: datetime):
    """Esta função retorna um relatório contendo todas as compras de um estabelecimento dentro de um período determinado.
    Argumentos:
    cardId : str (id único do cartão)
    initialDate: datetime (data inicial para buscas no banco)
    finalDate: datetime (data final para buscas no banco)"""
    try:
        con = DBC.db_connect()
        with con.cursor() as cur:
            sql ='''SELECT
              transaction_value,
              transaction_date,
              transaction_cpf,
              transaction_store_id,
              transaction_status
              
              FROM transaction 
              WHERE card_id =%s 
              AND
              transaction_date BETWEEN %s and %s'''
        
        initialDateQuery = datetime.combine(initialDate.date(),time.max)
        finalDateQuery = datetime.combine(finalDate.date(),time.max)
                    
        cur.execute(sql,(cardId,initialDateQuery,finalDateQuery))
        response = cur.fetchall

        if response:
            report = f'Relatório de compras feitas com o cartão de ID {cardId}'

            for t in response:
                report+=(
                    f'Valor:{t['transaction_value']}'
                    f'Data:{t['transaction_date']}'
                    f'CPF:{t['transaction_cpf']}'
                    f'ID do estabelecimento:{t['transaction_store_id']}')
            return response
        return f'Nenhum relatório de compra no cartão de ID:{cardId}'
    
    except pymysql.MySQLError as e:
            print(f"Erro :{e}")
            return "Erro no banco de dados"

