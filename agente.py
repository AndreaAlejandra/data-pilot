import json
import os
import unicodedata
import requests
from vendas import METRICAS, formatar

TOOLS = [{"type": "function", "function": {
    "name": nome, "description": descricao,
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False}
}} for nome, (_, _, descricao) in METRICAS.items()]


def escolher(pergunta, chave):
    if not chave:
        texto = unicodedata.normalize("NFKD", pergunta.lower()).encode("ascii", "ignore").decode()
        for nome, termos in [
            ("cancelamento", ["cancel"]), ("media_cliente", ["por cliente", "por comprador"]),
            ("ticket", ["ticket", "por pedido"]), ("clientes", ["cliente", "comprador"]),
            ("pedidos", ["pedido"]), ("receita", ["receita", "faturamento"])]:
            if any(t in texto for t in termos):
                return nome
        return None
    resposta = requests.post("https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {chave}"},
        json={"model": os.getenv("OPENROUTER_MODEL") or "openrouter/free",
              "messages": [{"role": "system", "content":
                  "Selecione uma ferramenta para a métrica solicitada no filtro atual. "
                  "Se a pergunta exigir outro filtro ou métrica indisponível, não chame nenhuma."},
                  {"role": "user", "content": pergunta}],
              "tools": TOOLS, "tool_choice": "auto"}, timeout=35)
    resposta.raise_for_status()
    chamadas = resposta.json()["choices"][0]["message"].get("tool_calls") or []
    if len(chamadas) == 1:
        funcao = chamadas[0]["function"]
        if json.loads(funcao["arguments"]) == {}:
            return funcao["name"]
    return None


def responder(df, pergunta, chave):
    nome = escolher(pergunta, chave)
    if nome not in METRICAS:
        return "Pergunte sobre uma das seis métricas por vez, usando o filtro lateral."
    calcular, titulo, descricao = METRICAS[nome]
    return f"**{titulo} · {formatar(nome, calcular(df))}**\n\n{descricao}.  \nFerramenta usada · `{nome}`"
