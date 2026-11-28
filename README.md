# clima-cache

API em Python (biblioteca padrão) que informa o clima atual de uma cidade. Usa a API pública [Open-Meteo](https://open-meteo.com), que não exige chave, e guarda as respostas em cache por 10 minutos para não repetir chamadas.

## Como rodar

```sh
python3 servidor.py
curl "http://127.0.0.1:8000/api/clima?cidade=Maués"
```

Resposta:

```json
{"cidade": "Maués", "uf": "Amazonas", "pais": "Brasil",
 "temperatura_c": 31.2, "vento_kmh": 9.5, "hora": "2026-11-28T12:00",
 "cache": false}
```

O campo `cache` indica se o dado veio da memória.

## Testes

```sh
python3 -m unittest -v
```

Os testes usam um buscador falso, então não precisam de internet.

## Estrutura

- `cache.py`: cache TTL com limite de tamanho (LRU) e trava para uso com threads.
- `clima.py`: geocodificação, consulta de previsão e regras do serviço.
- `servidor.py`: API HTTP com `http.server`, sem frameworks.
