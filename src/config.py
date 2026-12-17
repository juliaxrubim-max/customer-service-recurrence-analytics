"""Parâmetros e esquema. Nomes de colunas e valores são fictícios."""
JANELA_DIAS = 30                 # janela de retorno
INTERVALO_MAX_MIN = 15           # re-solicitação após encerramento por espera, em minutos (parâmetro da demonstração)
MOTIVO_ESPERA = "espera_longa"

ESQUEMA_TICKETS = ("id_ticket string, user_id string, data_criacao timestamp, data_encerramento timestamp, "
                   "fila string, tags string, motivo_encerramento string, atendido_humano boolean")
