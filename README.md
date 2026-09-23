# Technews

Radar leve para notícias de tecnologia e inteligência artificial.

O projeto coleta feeds RSS públicos, filtra notícias relevantes, remove duplicatas e entrega um conjunto pequeno de itens para um agente de IA resumir em português. A IA só é chamada quando surgem notícias novas.

## Fluxo

```text
RSS público → filtro local → deduplicação → até 5 itens → resumo em português → Telegram
```

## Características

- sem API paga obrigatória;
- sem banco de dados externo;
- coleta com a biblioteca padrão do Python;
- filtro por palavras-chave;
- deduplicação por URL;
- estado local em JSON;
- no máximo cinco notícias por execução;
- compatível com o modo `monitor-script` e `no-agent` do Hermes Cron;
- não contém tokens ou credenciais.

## Fontes padrão

- TechCrunch AI
- The Verge AI
- Ars Technica
- MIT Technology Review AI
- VentureBeat AI
- Hacker News
- Hugging Face
- arXiv cs.AI

## Uso local

```bash
python3 technews.py
```

Sem novidades, o resultado é `NO_CHANGE`. Para gerar uma mensagem pronta, sem IA:

```bash
python3 send_tech_news.py
```

O estado padrão fica em `state/news-feed-state.json`. Para escolher outro caminho:

```bash
TECHNEWS_STATE_FILE=/caminho/news-state.json python3 technews.py
```

## Uso com Hermes Cron

Use `technews.py` como `monitor-script`. O Hermes só chama o modelo quando a saída muda. A instrução do agente deve pedir um resumo curto em português, preservando cada link.

Para entrega sem IA, use `send_tech_news.py` em um cron `no-agent`.

## Segurança

O projeto não lê tokens. O token do Telegram, quando necessário, deve permanecer na configuração do Hermes e nunca no repositório.

## Licença

MIT.
