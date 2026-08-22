from src.services.DbSetup import DataBaseCon as DBC
import datetime,time
import pymysql
from langchain.tools import tool


@tool
def selectTransactionCPFLocation(cpf:str,initialDate:datetime,finalDate:datetime):
    """Esta função retorna uma tabela completa contendo valor, local, data e status de todas as
    transações feitas num CPF dentro de um espaço de tempo.
    Parâmetros:
    cpf: string - CPF a ser utilizado na busca.
    initialDate : date - data inicial para as buscas.
    finalDate : date - data final para as buscas."""

    try:
        con = DBC.db_connect()
        with con.cursor() as cur:
            sql = '''
                SELECT
                transaction_value as value,
                transaction_location as location,
                transaction_date as date,
                transaction_status as status
                FROM transactions
                WHERE transaction_cpf = %s and transaction_date BETWEEN %s and %s
                    '''
            initialDateQuery = datetime.combine(initialDate.date(),time.max)
            finalDateQuery = datetime.combine(finalDate.date(),time.max)
            cur.execute(sql,(cpf,initialDateQuery,finalDateQuery))
            
            response = cur.fetchall()
            if response:
                
                report = f'''Relatório localização e compras no CPF:{cpf}, entre as datas de 
                {initialDate} e {finalDate}\n'''
                for t in response:
                    report+=(
                        f'Localização:{t['location']}'
                        f'valor:{t['value']}'
                        f'date{t['date'].strftime('%d/%m/%Y %H:%M')}'
                        f'status:{t['status']}'
                    )
                return report
            return f'Nenhum relatório encontrado'
    
    except pymysql.MySQLError as e:
        print(f"Erro :{e}")
        return "Erro no banco de dados"
        
      