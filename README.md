# Technews

Coletor de notícias de tecnologia e inteligência artificial em Python. Lê oito feeds públicos, filtra itens por palavras-chave e imprime até cinco resultados novos por execução para leitura ou resumo automatizado.

## Comece aqui

Use Python 3.10 ou superior com acesso à internet. O script usa apenas a biblioteca padrão.

```bash
python3 technews.py
```

Quando há novidades, a saída começa com `NEW_TECH_ITEMS:` e lista fonte, data, título, URL e trecho de cada item. Sem novidades, imprime `NO_CHANGE`. Se alguma fonte falhar na coleta, o script inclui a linha `SOURCE_FAILURES:` ao final.

## Como funciona

[technews.py](technews.py) consulta oito feeds públicos, entre eles TechCrunch AI, The Verge AI, Hacker News, Hugging Face e arXiv (`cs.AI`). A deduplicação usa o hash SHA-256 da URL sem o fragmento, mantendo até 3.000 itens no histórico em `state/news-feed-state.json`. A saída mostra no máximo cinco itens por execução para limitar o contexto enviado a um modelo, mas todos os itens novos encontrados entram no histórico.

Para usar outro arquivo de estado:

```bash
TECHNEWS_STATE_FILE=./state/demo.json python3 technews.py
```

## Integração com Hermes Cron

Use `technews.py` como `monitor-script` para acionar um modelo apenas quando surgirem notícias novas. Ao pedir um resumo em português, instrua o agente a preservar os links de origem.

Para gerar uma mensagem pronta sem chamar um modelo, execute `python3 send_tech_news.py`. Havendo novidades, o script imprime a mensagem no terminal; sem novidades, encerra sem saída. O repositório não lê nem armazena tokens, e o envio ao Telegram depende da configuração externa do Hermes.

## Licença

[MIT](LICENSE).
