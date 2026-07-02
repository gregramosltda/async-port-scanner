import asyncio
import socket
from typing import Optional

class BannerGrabbing:
    """Classe responsável por extrair banners de serviços"""
    
    def __init__(self, timeout: float = 3.0):
        self.timeout = timeout
        self.banner_size = 1024
        
    async def get_banner(self, ip: str, port: int) -> Optional[str]:
        """Tenta extrair o banner do serviço na porta especificada"""
        try:
            # Conecta ao socket
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=self.timeout
            )
            
            # Envia requisição HTTP simples para serviços web
            if port in [80, 8080, 8000]:
                writer.write(b"HEAD / HTTP/1.0\r\n\r\n")
                await writer.drain()
            
            # Envia requisição SMTP
            elif port == 25:
                writer.write(b"EHLO test\r\n")
                await writer.drain()
            
            # Lê o banner
            banner = await asyncio.wait_for(
                reader.read(self.banner_size),
                timeout=self.timeout
            )
            
            writer.close()
            await writer.wait_closed()
            
            if banner:
                # Limpa e formata o banner
                banner_text = banner.decode('utf-8', errors='ignore').strip()
                # Pega apenas a primeira linha ou as primeiras 200 caracteres
                banner_lines = banner_text.split('\n')
                return banner_lines[0][:200] if banner_lines else banner_text[:200]
            
            return None
            
        except (asyncio.TimeoutError, ConnectionRefusedError, socket.error):
            return None
        except Exception as e:
            # Log do erro silenciosamente para não poluir a saída
            return None