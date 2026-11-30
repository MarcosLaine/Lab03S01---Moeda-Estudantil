"""QR Code do cupom de troca.

O QR Code guarda o próprio código do cupom (ABCD-2345): não substitui o texto,
só permite que a empresa parceira o leia com a câmera em vez de digitá-lo.
"""
import io

import segno

ESCALA = 8  # pixels por módulo: legível na tela do celular e no e-mail
BORDA = 4  # margem mínima exigida pela especificação do QR Code


def qrcode_png(texto):
    """Imagem PNG do QR Code, para anexar ao e-mail."""
    buffer = io.BytesIO()
    _qrcode(texto).save(buffer, kind="png", scale=ESCALA, border=BORDA)
    return buffer.getvalue()


def qrcode_data_uri(texto):
    """A mesma imagem como data URI, para o front exibir direto em um <img>."""
    return _qrcode(texto).png_data_uri(scale=ESCALA, border=BORDA)


def _qrcode(texto):
    # Correção de erro "M" recupera até 15% da imagem: aguenta uma tela riscada.
    return segno.make_qr(texto, error="m")
