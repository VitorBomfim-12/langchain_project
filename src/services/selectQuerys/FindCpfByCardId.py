from src.services.DbSetup import DataBaseCon as DBC
import pymysql



def findCpfByCardId(cardId : str):
    ''' Esta função retorna um relatório contendo todas as os CPFs que ja utizaram um cartão
    para realizar transações.
        Argumentos:
        cardId: id do cartão a ser analisado.    
    '''
    try:
        con = DBC.db_connect()
        with con.cursor() as cur:
            sql ='''SELECT

              transaction_cpf as CPF,
              SUM(transaction_value) as CPF_total_value,
              COUNT(*) as total_transactions

              FROM transaction 
              WHERE card_id = %s   
              GROUP BY transaction_cpf'''
        
                            
        cur.execute(sql,(cardId))
        response = cur.fetchall

        if response:
            report = f'Relatório de compras feitas com o cartão de ID {t.cardId}'

            data=response[0]            
            report+=(
                f'Valor:{data['transaction_value']}'
                f'Data:{data['transaction_date']}'
                f'CPF:{data['transaction_cpf']}'
                f'ID do estabelecimento:{data['transaction_store_id']}')
            return response
        return f'Nenhum relatório de compra no cartão de ID:{cardId}'
    
    except pymysql.MySQLError as e:
            print(f"Erro :{e}")
            return "Erro no banco de dados"

