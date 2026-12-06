"""
Gerador de planilha sintética de ordens de produção (versão white-label).

Permite executar todo o fluxo do sistema (ETL -> SQLite -> Treino ML -> Algoritmo Genético -> Painel React)
sem depender de dados corporativos reais.

Uso:
    python generate_sample_data.py
    python generate_sample_data.py --output ../data/dados_producao.xlsx --aeronaves 11 --ordens 350 --seed 42
"""

from __future__ import annotations

import argparse
import os
import random
from datetime import datetime, timedelta

import pandas as pd

FASES_SINTETICAS = [
    ("F01", "Planej. Estrutural Asa", "CT-101", "Célula Estrutural Asa"),
    ("F02", "Planej. Equipagem Asa", "CT-102", "Equipagem e Cablagens Asa"),
    ("F04", "Planej. Empenagem", "CT-104", "Montagem de Empenagem"),
    ("F05", "Planej. Junção Estrutural", "CT-105", "Integração Asa-Fuselagem"),
    ("F06", "Planej. Montagem Final 1", "CT-106", "Sistemas Elétricos e Power On"),
    ("F07", "Planej. Montagem Final 2", "CT-107", "Sistemas Hidráulicos e Cabine"),
    ("F08", "Planej. Montagem Final 3", "CT-108", "Motores e Pressurização"),
    ("F09", "Planej. Linha de Voo", "CT-109", "Preparação para Voo"),
    ("F10", "Planej. Pintura", "CT-110", "Cabine de Pintura Externa"),
    ("F11", "Planej. Configuráveis", "CT-111", "Itens Configuráveis"),
]

MATERIAIS_EXEMPLO = [
    "Conjunto de cablagem principal",
    "Atuador hidráulico de superfície de comando",
    "Painel estrutural de fuselagem",
    "Suporte de fixação de aviônicos",
    "Duto de ar condicionado e pressurização",
    "Módulo de distribuição elétrica",
    "Revestimento acústico de cabine",
    "Carenagem de junção asa-fuselagem",
    "Sensor de monitoramento de combustível",
    "Conjunto de tubulação pneumática",
]

COMENTARIOS_POR_STATUS = {
    "TRAVADA": [
        "Ordem bloqueada aguardando liberação de engenharia",
        "Travamento por revisão técnica de desenho",
    ],
    "FALTA MATERIAL": [
        "Componente pendente de entrega do fornecedor",
        "Item em falta no almoxarifado central",
    ],
    "QUALIDADE": [
        "Retida para inspeção dimensional de qualidade",
        "Aguardando laudo de ensaio não destrutivo",
    ],
    "EM EXECUÇÃO": [
        "Operação em andamento na estação",
        "Montagem em curso dentro do prazo",
    ],
    "LIBERADA": [
        "Material alocado e pronto para início",
        "Liberada pelo planejamento para execução",
    ],
    "ENCERRAR": [
        "Operação concluída aguardando apontamento final",
        "Pronta para fechamento administrativo",
    ],
}


def gerar_ordens_sinteticas(
    num_aeronaves: int = 11,
    num_ordens: int = 350,
    seed: int = 42,
) -> pd.DataFrame:
    """Gera um DataFrame sintético compatível com backend/sync_data.py."""
    rng = random.Random(seed)
    hoje = datetime.today()

    # Cria aeronaves fictícias com perfis distintos de criticidade (baixo, médio, alto risco)
    aeronaves = [str(101 + i) for i in range(num_aeronaves)]
    perfis_risco: dict[str, str] = {}
    for idx, ns in enumerate(aeronaves):
        if idx % 4 == 0:
            perfis_risco[ns] = "alto"
        elif idx % 3 == 0:
            perfis_risco[ns] = "medio"
        else:
            perfis_risco[ns] = "baixo"

    pesos_status_por_perfil = {
        "alto": {
            "TRAVADA": 0.22,
            "FALTA MATERIAL": 0.25,
            "QUALIDADE": 0.13,
            "EM EXECUÇÃO": 0.20,
            "LIBERADA": 0.12,
            "ENCERRAR": 0.08,
        },
        "medio": {
            "TRAVADA": 0.10,
            "FALTA MATERIAL": 0.12,
            "QUALIDADE": 0.08,
            "EM EXECUÇÃO": 0.35,
            "LIBERADA": 0.23,
            "ENCERRAR": 0.12,
        },
        "baixo": {
            "TRAVADA": 0.03,
            "FALTA MATERIAL": 0.04,
            "QUALIDADE": 0.03,
            "EM EXECUÇÃO": 0.42,
            "LIBERADA": 0.32,
            "ENCERRAR": 0.16,
        },
    }

    registros = []
    for i in range(num_ordens):
        ns = rng.choice(aeronaves)
        perfil = perfis_risco[ns]
        plan_mrp, desc_planej, ct, desc_ct = rng.choice(FASES_SINTETICAS)

        mapa_pesos = pesos_status_por_perfil[perfil]
        status = rng.choices(
            population=list(mapa_pesos.keys()),
            weights=list(mapa_pesos.values()),
            k=1,
        )[0]

        if perfil == "alto":
            delta_dias = rng.randint(-45, 10)
        elif perfil == "medio":
            delta_dias = rng.randint(-15, 25)
        else:
            delta_dias = rng.randint(5, 60)

        data_pipo = (hoje + timedelta(days=delta_dias)).strftime("%Y-%m-%d")

        tem_pendencia = status in {"TRAVADA", "FALTA MATERIAL", "QUALIDADE"}
        pendencia = f"PEND-{status[:4]}" if tem_pendencia else ""
        status_usuario = "BLOQ" if tem_pendencia else ("ENCE" if status == "ENCERRAR" else "LIB")

        registros.append(
            {
                "PIPO": data_pipo,
                "ORDEM": f"90{i + 1:05d}",
                "MATERIAL": f"MAT-{rng.randint(1000, 9999)}",
                "TEXTO BREVE DO MATERIAL": rng.choice(MATERIAIS_EXEMPLO),
                "PLAN MRP": plan_mrp,
                "DESCRIÇÃO PLANEJ": desc_planej,
                "STATUS USUÁRIO": status_usuario,
                "CT": ct,
                "DESC. CT": desc_ct,
                "PENDENCIA": pendencia,
                "STATUS": status,
                "COMENTÁRIO": rng.choice(COMENTARIOS_POR_STATUS[status]),
                "NS": ns,
            }
        )

    return pd.DataFrame(registros)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera uma planilha Excel sintética compatível com o ETL do sistema PPCP."
    )
    parser.add_argument(
        "--output",
        default=os.path.join(os.path.dirname(__file__), "..", "data", "dados_producao.xlsx"),
        help="Caminho de saída do arquivo Excel (.xlsx).",
    )
    parser.add_argument(
        "--aeronaves",
        type=int,
        default=11,
        help="Quantidade de aeronaves sintéticas (padrão: 11).",
    )
    parser.add_argument(
        "--ordens",
        type=int,
        default=350,
        help="Quantidade total de ordens de produção (padrão: 350).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente aleatória para reprodutibilidade (padrão: 42).",
    )
    args = parser.parse_args()

    output_path = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df = gerar_ordens_sinteticas(
        num_aeronaves=args.aeronaves,
        num_ordens=args.ordens,
        seed=args.seed,
    )

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="ORDENS", index=False)

    print(f"Planilha sintética gerada com sucesso em: {output_path}")
    print(f"Total de registros: {len(df)} | Aeronaves: {df['NS'].nunique()}")


if __name__ == "__main__":
    main()
