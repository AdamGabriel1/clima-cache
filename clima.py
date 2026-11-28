"""Consulta o clima atual pela API pública Open-Meteo (sem chave), com cache."""

import json
import urllib.parse
import urllib.request
from typing import Callable

from cache import TTLCache

GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
PREVISAO = "https://api.open-meteo.com/v1/forecast"

Buscador = Callable[[str], dict]


def buscar_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


class ServicoClima:
    def __init__(self, cache: TTLCache, buscar: Buscador = buscar_json):
        self.cache = cache
        self.buscar = buscar

    def _localizar(self, cidade: str) -> dict:
        url = GEOCODING + "?" + urllib.parse.urlencode({"name": cidade, "count": 1, "language": "pt"})
        resultados = self.buscar(url).get("results") or []
        if not resultados:
            raise LookupError(f"cidade não encontrada: {cidade}")
        r = resultados[0]
        return {"nome": r["name"], "uf": r.get("admin1", ""), "pais": r.get("country", ""),
                "latitude": r["latitude"], "longitude": r["longitude"]}

    def clima_atual(self, cidade: str) -> dict:
        chave = cidade.strip().lower()
        if not chave:
            raise ValueError("informe o nome da cidade")
        cacheado = self.cache.obter(chave)
        if cacheado is not None:
            return {**cacheado, "cache": True}

        local = self._localizar(cidade)
        url = PREVISAO + "?" + urllib.parse.urlencode({
            "latitude": local["latitude"], "longitude": local["longitude"], "current_weather": "true",
        })
        atual = self.buscar(url).get("current_weather")
        if not atual:
            raise RuntimeError("serviço de clima não retornou dados")
        resultado = {
            "cidade": local["nome"], "uf": local["uf"], "pais": local["pais"],
            "temperatura_c": atual["temperature"], "vento_kmh": atual["windspeed"],
            "hora": atual["time"],
        }
        self.cache.guardar(chave, resultado)
        return {**resultado, "cache": False}
