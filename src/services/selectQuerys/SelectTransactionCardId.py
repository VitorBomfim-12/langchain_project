from src.services.DbSetup import DataBaseCon as DBC
from src.schemas.requestDTOs.cardIdDTO import CardIdDTO
import pymysql
from datetime import datetime,time


def findTransactionByCardId(t:CardIdDTO):

    try:
        con = DBC.db_connect()
        with con.cursor() as cur:
            sql ='''SELECT
              transaction_value,
              transaction_date,
              transaction_cpf,
              transaction_store_id
              
              FROM transaction 
              WHERE card_id =%s 
              AND
              transaction_date BETWEEN %s and %s'''
        
        initialDateQuery = datetime.combine(t.initialDate.date(),time.max)
        finalDateQuery = datetime.combine(t.finalDate.date(),time.max)
                    
        cur.execute(sql,(t.cardId,initialDateQuery,finalDateQuery))
        response = cur.fetchall

        if response:
            report = f'Relatório de compras feitas com o cartão de ID {t.cardId}'

            for t in response:
                report+=(
                    f'Valor:{t['transaction_value']}'
                    f'Data:{t['transaction_date']}'
                    f'CPF:{t['transaction_cpf']}'
                    f'ID do estabelecimento:{t['transaction_store_id']}')
            return response
        return f'Nenhum relatório de compra no cartão de ID:{t.cardId}'
    
    except pymysql.MySQLError as e:
            print(f"Erro :{e}")
            return "Erro no banco de dados"

