import os
import shutil
import tempfile
import pandas as pd
from sqlalchemy import create_engine
from constants import classificar_fase
from dotenv import load_dotenv

# Carrega variáveis do .env
load_dotenv()

# Caminho configurável via .env
excel_env = os.getenv("EXCEL_PATH", "../data/dados_producao.xlsx")
EXCEL_FILE = os.path.join(os.path.dirname(__file__), excel_env)
DB_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "ppcp.db")

def run_etl():
    print("Iniciando processo de ETL...")
    
    # 1. Cópia segura para evitar lock do Windows (PermissionError)
    temp_dir = tempfile.gettempdir()
    temp_excel = os.path.join(temp_dir, "temp_dados_producao.xlsx")
    
    if not os.path.exists(EXCEL_FILE):
        raise FileNotFoundError(f"Arquivo Excel não encontrado no caminho: {EXCEL_FILE}")
        
    print(f"Copiando arquivo para área temporária: {temp_excel}")
    shutil.copy2(EXCEL_FILE, temp_excel)

    try:
        # 2. Leitura dos dados forçando tipagem como string para ORDEM e CT
        print("Lendo dados do Excel...")
        excel_file_obj = pd.ExcelFile(temp_excel, engine="openpyxl")
        sheet_to_read = "ORDENS" if "ORDENS" in excel_file_obj.sheet_names else excel_file_obj.sheet_names[0]
        df = pd.read_excel(
            excel_file_obj,
            sheet_name=sheet_to_read,
            dtype={"ORDEM": str, "CT": str, "ns": str, "NS": str}
        )
        
        # 3. Limpeza
        print("Limpando e normalizando os dados...")
        df.dropna(how='all', inplace=True)
        
        # Dicionário de Mapeamento
        colunas_map = {
            "PIPO": "data_pipo",
            "ORDEM": "ordem",
            "MATERIAL": "material",
            "TEXTO BREVE DO MATERIAL": "texto_breve",
            "TEXTO BREVE MATERIAL": "texto_breve", # Fallback para outro nome
            "PLAN MRP": "plan_mrp",
            "DESCRIÇÃO PLANEJ": "desc_planej",
            "STATUS USUÁRIO": "status_usuario",
            "STATUS USUARIO": "status_usuario",
            "CT": "ct",
            "DESC. CT": "desc_ct",
            "PENDENCIA": "pendencia",
            "STATUS": "status",
            "COMENTÁRIO": "comentario",
            "COMENTARIO": "comentario",
            "NS DO AVIÃO": "ns_aviao",
            "NS DO AVIAO": "ns_aviao",
            "NS": "ns_aviao", # Nome real na planilha
            "FASE": "fase"
        }
        
        # Renomeia as colunas, ignorando as que não existirem no mapeamento
        # Caso não encontre no mapa genérico, tenta sanitizar
        df = df.rename(columns=lambda x: colunas_map.get(str(x).upper().strip(), str(x).lower().strip().replace(' ', '_')))
        
        # Verifica se alguma coluna obrigatória básica existe antes de prosseguir
        if 'ordem' not in df.columns:
            # Caso a estrutura mude drasticamente
            pass

        # Mapeamento genérico (white-label) de códigos de planejamento para fases da Montagem Final
        MAPEAMENTO_MRP_FASE = {
            "F01": "JUNÇÃO ASA / ASA",
            "F02": "EQUIPAGEM DE ASA (Sistemas, Cablagens e Comandos)",
            "F03": "PINTURA DE EMPENAGENS",
            "F04": "EQUIPAGEM DE EMPENAGEM (Vertical e Horizontal)",
            "F05": "JUNÇÃO ASA / FUSELAGEM (Integração Estrutural)",
            "F06": "MONTAGEM FINAL 1 (Sistemas Elétricos e Power On)",
            "F07": "MONTAGEM FINAL 2 (Sistemas Hidráulicos e Cabine)",
            "F08": "MONTAGEM FINAL 3 (Motores, Pressurização e Pesagem)",
            "F09": "PREPARAÇÃO PARA VOO",
            "F10": "PINTURA EXTERNA",
            "F11": "PEÇAS CONFIGURÁVEIS",
        }

        # Limpa valores inválidos na coluna de NS do avião
        if 'ns_aviao' in df.columns:
            df['ns_aviao'] = df['ns_aviao'].replace({'#N/D': 'S/ NS', '#N/A': 'S/ NS'}).fillna('S/ NS')
            df['ns_aviao'] = df['ns_aviao'].astype(str).str.strip()

        # Lógica de aplicação obrigatória no Pandas
        if 'plan_mrp' in df.columns:
            df['plan_mrp'] = df['plan_mrp'].astype(str).str.strip()
            df['sub_fase'] = df['plan_mrp'].map(MAPEAMENTO_MRP_FASE).fillna('Outros')
        else:
            df['sub_fase'] = 'Outros'
            
        # Fixa a macro_fase para estruturar a UI
        df['fase_macro'] = 'MONTAGEM FINAL'
            
        # Formatar a data PIPO para DD/MM/YYYY
        if 'data_pipo' in df.columns:
            df['data_pipo'] = pd.to_datetime(df['data_pipo'], errors='coerce').dt.strftime('%d/%m/%Y').fillna('')
            
        # Tratamento de Nulos e Tipagem: preencher valores NaN e forçar string
        text_cols = ['material', 'texto_breve', 'plan_mrp', 'desc_planej', 'status_usuario', 'ct', 'desc_ct', 'pendencia', 'status', 'comentario', 'ns_aviao', 'fase_macro', 'sub_fase']
        for col in text_cols:
            if col in df.columns:
                df[col] = df[col].fillna("").astype(str)
                # Remove o ".0" de floats que viraram string (ex: '1.0' -> '1')
                df[col] = df[col].apply(lambda x: x[:-2] if str(x).endswith('.0') else x)

        # Regra de Negócio: Filtrar e normalizar NS
        if 'ns_aviao' in df.columns:
            df = df[df['ns_aviao'].str.strip() != '']
            
            def normalizar_ns(ns):
                ns_str = str(ns).strip()
                # Se for número e tiver mais de 3 dígitos (ex: 10013, 20020), extrai o número final
                if ns_str.isdigit() and len(ns_str) > 3:
                    return str(int(ns_str[-3:]))
                return ns_str
                
            df['ns_aviao'] = df['ns_aviao'].apply(normalizar_ns)
                
        # Garante que a ordem seja string, e remove NaNs da chave primária
        if 'ordem' in df.columns:
            df.dropna(subset=['ordem'], inplace=True)
            df['ordem'] = df['ordem'].astype(str)
        else:
            raise KeyError("A coluna 'ORDEM' não foi encontrada no arquivo Excel. Ela é obrigatória.")

        # 4. Inserção no SQLite
        print(f"Salvando dados no banco SQLite: {DB_FILE}")
        
        # Garante que a pasta data exista
        os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
        
        engine = create_engine(f"sqlite:///{os.path.abspath(DB_FILE)}")
        
        # Salva a tabela principal de ordens
        df.to_sql("ordens_producao", con=engine, if_exists="replace", index=False)
        
        # Cria a tabela dim_avioes_fases (distinct de aviões e fases_macro)
        df_dim = df[['ns_aviao', 'fase_macro']].drop_duplicates().dropna()
        # Renomeia a coluna no BD ou recria. Vamos chamar a coluna de fase no BD para manter compatibilidade,
        # ou alterar o schema. Vamos alterar o schema para fase_macro.
        df_dim.to_sql("dim_avioes_fases", con=engine, if_exists="replace", index=False)
        
        print(f"ETL finalizado com sucesso! {len(df)} ordens processadas.")
        
    finally:
        # 5. Limpeza do arquivo temporário
        if os.path.exists(temp_excel):
            os.remove(temp_excel)
            print(f"Arquivo temporário removido: {temp_excel}")

if __name__ == "__main__":
    run_etl()
