import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('pt_BR')

# Configurações do Volume
TOTAL_SOLO_OWNERS = 10
TOTAL_SHARED_OWNERS = 10
TOTAL_STORES = 15
TX_PER_STORE = 50

START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 8, 20)

def random_date(start, end):
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)

def clean_cpf():
    return fake.cpf().replace('.', '').replace('-', '')

def clean_cnpj():
    return fake.cnpj().replace('.', '').replace('/', '').replace('-', '')

def random_card_id():
    return random.randint(100000, 999999)

def generate_location(base_lat=None, base_lon=None, distant=False):
    if distant or base_lat is None:
        # Gera localização aleatória pelo Brasil
        lat = random.uniform(-30.0, 4.0)
        lon = random.uniform(-70.0, -35.0)
    else:
        # Perto da loja (variação mínima)
        lat = base_lat + random.uniform(-0.01, 0.01)
        lon = base_lon + random.uniform(-0.01, 0.01)
    return lon, lat

def main():
    owners = []
    stores = []
    store_owners = []
    transactions = []

    print("Gerando dados básicos...")

    # 1. Gerar 20 Donos (1 a 10 = Solo, 11 a 20 = Sociedade)
    for i in range(1, TOTAL_SOLO_OWNERS + TOTAL_SHARED_OWNERS + 1):
        owners.append({
            'id': i,
            'name': fake.name(),
            'cpf': clean_cpf(),
            'birthday': fake.date_of_birth(minimum_age=18, maximum_age=65).strftime('%Y-%m-%d')
        })

    # 2. Gerar 15 Lojas (1 a 10 = Próprias, 11 a 15 = Sociedade)
    for i in range(1, TOTAL_STORES + 1):
        lon, lat = generate_location()
        stores.append({
            'id': i,
            'store_name': fake.company(),
            'store_type': 'Varejo' if i % 2 == 0 else 'Serviços',
            'cnpj': clean_cnpj(),
            'mcc_code': str(random.randint(1000, 9999)),
            'transaction_value_limit': round(random.uniform(5000.0, 20000.0), 4),
            'is_active': True,
            'eletronic_fence': 500.00,
            'lon': lon,
            'lat': lat
        })

    # 3. Mapear Store_Owners
    # Donos 1 a 10 têm suas próprias lojas 1 a 10
    for i in range(1, 11):
        store_owners.append({'owner_id': i, 'store_id': i})
    
    # Donos 11 a 20 dividem as lojas 11 a 15 (2 donos por loja)
    # 11 e 12 -> Loja 11 | 13 e 14 -> Loja 12, etc.
    owner_idx = 11
    for store_id in range(11, 16):
        store_owners.append({'owner_id': owner_idx, 'store_id': store_id})
        store_owners.append({'owner_id': owner_idx + 1, 'store_id': store_id})
        owner_idx += 2

    # Vamos criar um conluio fixo para testes: 
    # Dono 12 (Sócio da Loja 11) vai ter também uma Loja 16 solo para simular fraude cruzada
    stores.append({
            'id': 16, 'store_name': 'Loja Laranja de Conluio', 'store_type': 'Serviços',
            'cnpj': clean_cnpj(), 'mcc_code': '5999', 'transaction_value_limit': 50000.0,
            'is_active': True, 'eletronic_fence': 500.00, 'lon': -45.88, 'lat': -23.18
        })
    store_owners.append({'owner_id': 12, 'store_id': 16})

    # 4. Gerar Transações e Injetar Casos de Fraude
    tx_id = 1
    for store in stores:
        # Encontrar o dono principal para a fraude de autofinanciamento
        store_id = store['id']
        related_owners = [so['owner_id'] for so in store_owners if so['store_id'] == store_id]
        primary_owner = next(o for o in owners if o['id'] == related_owners[0])
        
        txs_for_this_store = []
        
        while len(txs_for_this_store) < TX_PER_STORE:
            case = random.choices(
                ['normal', 'self_finance', 'rapid_same_cpf', 'rapid_diff_cpf', 'geo_leap_cpf', 'geo_leap_card', 'collusion'],
                weights=[60, 5, 5, 5, 5, 5, 5], k=1
            )[0]

            base_date = random_date(START_DATE, END_DATE)
            base_card = random_card_id()
            base_cpf = clean_cpf()
            tx_lon, tx_lat = generate_location(store['lon'], store['lat'])

            if case == 'normal':
                txs_for_this_store.append({
                    'id': tx_id, 'val': round(random.uniform(10.0, 500.0), 4),
                    'date': base_date, 'cpf': base_cpf, 'lon': tx_lon, 'lat': tx_lat,
                    'card': base_card, 'status': 'APPROVED', 'risk': 'LOW', 'store': store_id
                })
                tx_id += 1

            elif case == 'self_finance':
                # Autofinanciamento: CPF do dono na própria loja
                txs_for_this_store.append({
                    'id': tx_id, 'val': round(random.uniform(1000.0, 3000.0), 4),
                    'date': base_date, 'cpf': primary_owner['cpf'], 'lon': tx_lon, 'lat': tx_lat,
                    'card': base_card, 'status': 'PENDING', 'risk': 'HIGH', 'store': store_id
                })
                tx_id += 1

            elif case == 'rapid_same_cpf':
                # Ataque de teste: Mesmo CPF, Mesmo Cartão, Frações de segundos/minutos
                for _ in range(4):
                    base_date += timedelta(seconds=random.randint(15, 60))
                    txs_for_this_store.append({
                        'id': tx_id, 'val': round(random.uniform(2.0, 15.0), 4),
                        'date': base_date, 'cpf': base_cpf, 'lon': tx_lon, 'lat': tx_lat,
                        'card': base_card, 'status': random.choice(['REJECTED', 'CHARGEBACK']), 
                        'risk': 'HIGH', 'store': store_id
                    })
                    tx_id += 1

            elif case == 'rapid_diff_cpf':
                # Teste massivo: Cartão vazado (Mesmo cartão, vários CPFs seguidos)
                for _ in range(4):
                    base_date += timedelta(seconds=random.randint(15, 60))
                    txs_for_this_store.append({
                        'id': tx_id, 'val': round(random.uniform(50.0, 200.0), 4),
                        'date': base_date, 'cpf': clean_cpf(), 'lon': tx_lon, 'lat': tx_lat,
                        'card': base_card, 'status': random.choice(['REJECTED', 'CHARGEBACK']), 
                        'risk': 'HIGH', 'store': store_id
                    })
                    tx_id += 1

            elif case == 'geo_leap_cpf':
                # Salto geográfico impossível (Mesmo CPF)
                # Tx 1: Perto da loja
                txs_for_this_store.append({
                    'id': tx_id, 'val': round(random.uniform(100.0, 500.0), 4),
                    'date': base_date, 'cpf': base_cpf, 'lon': tx_lon, 'lat': tx_lat,
                    'card': base_card, 'status': 'APPROVED', 'risk': 'MEDIUM', 'store': store_id
                })
                tx_id += 1
                # Tx 2: 3 minutos depois do outro lado do Brasil
                far_lon, far_lat = generate_location(distant=True)
                base_date += timedelta(minutes=3)
                txs_for_this_store.append({
                    'id': tx_id, 'val': round(random.uniform(100.0, 500.0), 4),
                    'date': base_date, 'cpf': base_cpf, 'lon': far_lon, 'lat': far_lat,
                    'card': random_card_id(), 'status': 'CHARGEBACK', 'risk': 'HIGH', 'store': store_id
                })
                tx_id += 1

            elif case == 'collusion':
                # Sócio comprando da loja do outro
                # Dono 11 (que tem a Loja 11 junto com o Dono 12) compra na Loja 16 (Exclusiva do Dono 12)
                col_owner = next(o for o in owners if o['id'] == 11)
                txs_for_this_store.append({
                    'id': tx_id, 'val': round(random.uniform(5000.0, 9000.0), 4),
                    'date': base_date, 'cpf': col_owner['cpf'], 'lon': tx_lon, 'lat': tx_lat,
                    'card': base_card, 'status': 'PENDING', 'risk': 'HIGH', 'store': 16 # Força ir pra loja laranja
                })
                tx_id += 1

        # Limitar para não passar muito de 50 por loja na variação dos loops
        transactions.extend(txs_for_this_store[:TX_PER_STORE])

    print(f"Geradas {len(transactions)} transações. Escrevendo arquivo SQL...")

    # 5. Escrever Arquivo SQL
    with open('seed_caronte.sql', 'w', encoding='utf-8') as f:
        f.write("USE financial_data;\n\n")
        f.write("SET FOREIGN_KEY_CHECKS = 0;\n")
        f.write("TRUNCATE TABLE transactions;\n")
        f.write("TRUNCATE TABLE store_owners;\n")
        f.write("TRUNCATE TABLE owners;\n")
        f.write("TRUNCATE TABLE store;\n")
        f.write("SET FOREIGN_KEY_CHECKS = 1;\n\n")

        # Inserts de Owners
        for o in owners:
            f.write(f"INSERT INTO owners (id, name, cpf, birthday) VALUES ({o['id']}, '{o['name']}', '{o['cpf']}', '{o['birthday']}');\n")
        f.write("\n")

        # Inserts de Stores
        for s in stores:
            f.write(f"INSERT INTO store (id, store_name, store_type, cnpj, mcc_code, transaction_value_limit, is_active, eletronic_fence, location) "
                    f"VALUES ({s['id']}, '{s['store_name']}', '{s['store_type']}', '{s['cnpj']}', '{s['mcc_code']}', {s['transaction_value_limit']}, "
                    f"{s['is_active']}, {s['eletronic_fence']}, ST_GeomFromText('POINT({s['lon']} {s['lat']})'));\n")
        f.write("\n")

        # Inserts de Store_Owners
        for so in store_owners:
            f.write(f"INSERT INTO store_owners (owner_id, store_id) VALUES ({so['owner_id']}, {so['store_id']});\n")
        f.write("\n")

        # Inserts de Transactions
        for t in transactions:
            reason = "NULL"
            if t['status'] in ['CHARGEBACK', 'REJECTED']:
                reason = f"'{random.choice(['Suspeita de Fraude', 'Contestação do Cliente', 'Saldo Insuficiente'])}'"
            
            f.write(f"INSERT INTO transactions (id, transaction_value, transaction_date, transaction_cpf, transaction_location, "
                    f"card_id, transaction_status, transaction_risk, reason, transaction_store_id) "
                    f"VALUES ({t['id']}, {t['val']}, '{t['date'].strftime('%Y-%m-%d %H:%M:%S')}', '{t['cpf']}', "
                    f"ST_GeomFromText('POINT({t['lon']} {t['lat']})'), {t['card']}, '{t['status']}', '{t['risk']}', {reason}, {t['store']});\n")

    print("✅ seed_caronte.sql criado com sucesso!")

if __name__ == "__main__":
    main()