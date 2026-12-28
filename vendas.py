from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent


def preparar():
    df = pd.read_csv(ROOT / "sales.csv", dtype={"pedido_id": str, "cliente_id": str})
    df["data"] = pd.to_datetime(df.data, format="%Y-%m-%d")
    df["status"] = df.status.str.strip().str.lower().replace("concluído", "concluido")
    df = df.drop_duplicates().copy()
    if (df.isna().any().any() or df.pedido_id.duplicated().any()
            or not df.status.isin(["concluido", "cancelado", "pendente"]).all()):
        raise ValueError("Confira campos vazios, pedidos divergentes e status.")
    df["receita"] = (df.quantidade * df.preco_unitario).round(2)
    df.to_csv(ROOT / "limpo.csv", sep=";", decimal=",", index=False)


def carregar():
    return pd.read_csv(ROOT / "limpo.csv", sep=";", decimal=",",
                       parse_dates=["data"], dtype={"pedido_id": str, "cliente_id": str})


def concluidos(df):
    return df[df.status == "concluido"]


def receita(df):
    return round(concluidos(df).receita.sum(), 2)


def pedidos(df):
    return len(concluidos(df))


def clientes(df):
    return concluidos(df).cliente_id.nunique()


def ticket(df):
    return receita(df) / pedidos(df) if pedidos(df) else None


def media_cliente(df):
    return receita(df) / clientes(df) if clientes(df) else None


def cancelamento(df):
    return 100 * df.status.eq("cancelado").mean() if len(df) else None


def formatar(nome, valor):
    if valor is None:
        return "Sem dados"
    if nome in ("pedidos", "clientes"):
        return str(valor)
    numero = f"{valor:,.2f}".translate(str.maketrans(".,", ",."))
    return numero + "%" if nome == "cancelamento" else "R$ " + numero


METRICAS = {
    "receita": (receita, "Receita total", "Soma das vendas concluídas"),
    "pedidos": (pedidos, "Pedidos", "Quantidade de pedidos concluídos"),
    "ticket": (ticket, "Ticket médio", "Valor médio por pedido concluído"),
    "clientes": (clientes, "Clientes únicos", "Compradores distintos com compra concluída"),
    "media_cliente": (media_cliente, "Receita por cliente", "Receita média por comprador único"),
    "cancelamento": (cancelamento, "Taxa de cancelamento", "Percentual de cancelados entre todos os pedidos"),
}

if __name__ == "__main__":
    preparar()
