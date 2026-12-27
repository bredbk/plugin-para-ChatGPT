"""Geração de voz sincronizada com a animação (a voz define o tempo das cenas)."""
from .timeline import ErroEpisodio, cena_no_quadro, gerar_voz, validar_episodio

__all__ = ["ErroEpisodio", "cena_no_quadro", "gerar_voz", "validar_episodio"]
