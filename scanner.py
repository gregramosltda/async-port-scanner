#!/usr/bin/env python3
"""
Port Scanner Assíncrono com Banner Grabbing
Uso: python scanner.py <IP> <portas>
Exemplo: python scanner.py 192.168.1.1 20-100
         python scanner.py google.com 80,443,8080
"""

import asyncio
import sys
import time
from typing import List, Tuple, Optional
from datetime import datetime
import socket
from colorama import init, Fore, Style

# Importações locais
from utils import validate_ip, validate_ports, get_service_name
from banner_grabber import BannerGrabbing

# Inicializa colorama para output colorido
init(autoreset=True)

class AsyncPortScanner:
    """Scanner de portas assíncrono com banner grabbing"""
    
    def __init__(self, timeout: float = 1.0, max_concurrent: int = 100):
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.banner_grabber = BannerGrabbing(timeout=timeout)
        self.open_ports = []
        
    async def scan_port(self, ip: str, port: int) -> Optional[Tuple[int, str, str]]:
        """
        Escaneia uma porta individual e tenta capturar o banner
        Retorna: (porta, serviço, banner) ou None se fechada
        """
        async with self.semaphore:
            try:
                # Tenta conectar à porta
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=self.timeout
                )
                
                # Porta está aberta!
                writer.close()
                await writer.wait_closed()
                
                # Tenta capturar o banner
                banner = await self.banner_grabber.get_banner(ip, port)
                service = get_service_name(port)
                
                return (port, service, banner)
                
            except (asyncio.TimeoutError, ConnectionRefusedError, socket.error):
                return None
            except Exception:
                return None
    
    async def scan_ports(self, ip: str, ports: List[int]) -> List[Tuple[int, str, str]]:
        """
        Escaneia múltiplas portas assincronamente
        """
        print(f"{Fore.CYAN}🔍 Iniciando scan em {ip}...")
        print(f"{Fore.YELLOW}📡 Portas alvo: {len(ports)} portas")
        print(f"{Fore.YELLOW}⚡ Concorrência: {self.semaphore._value} conexões simultâneas")
        print("-" * 60)
        
        start_time = time.time()
        
        # Cria tarefas para todas as portas
        tasks = [self.scan_port(ip, port) for port in ports]
        
        # Executa todas as tarefas concorrentemente
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filtra apenas resultados positivos
        open_ports = []
        for result in results:
            if result and isinstance(result, tuple):
                open_ports.append(result)
        
        elapsed_time = time.time() - start_time
        
        # Exibe resultados
        self.display_results(ip, open_ports, elapsed_time)
        
        return open_ports
    
    def display_results(self, ip: str, open_ports: List[Tuple[int, str, str]], elapsed_time: float):
        """Exibe os resultados formatados"""
        print(f"\n{Fore.GREEN}✅ Scan concluído em {elapsed_time:.2f} segundos")
        print(f"{Fore.CYAN}📊 Portas abertas encontradas: {len(open_ports)}")
        print("-" * 60)
        
        if not open_ports:
            print(f"{Fore.RED}❌ Nenhuma porta aberta encontrada.")
            return
        
        # Tabela de resultados
        print(f"{Fore.WHITE}{'PORTA':<10} {'SERVIÇO':<15} {'BANNER':<50}")
        print("-" * 75)
        
        for port, service, banner in sorted(open_ports):
            banner_display = banner[:47] + "..." if banner and len(banner) > 50 else banner or ""
            print(f"{Fore.GREEN}{port:<10} {Fore.YELLOW}{service:<15} {Fore.WHITE}{banner_display}")
    
    def save_results(self, filename: str, ip: str, open_ports: List[Tuple[int, str, str]]):
        """Salva os resultados em um arquivo"""
        with open(filename, 'w') as f:
            f.write(f"Resultados do Scan - {ip}\n")
            f.write(f"Data: {datetime.now()}\n")
            f.write("=" * 60 + "\n\n")
            
            for port, service, banner in sorted(open_ports):
                f.write(f"Porta {port} ({service}):\n")
                if banner:
                    f.write(f"  Banner: {banner}\n")
                f.write("-" * 40 + "\n")

async def main():
    """Função principal do scanner"""
    if len(sys.argv) < 3:
        print(f"{Fore.RED}Uso: python scanner.py <IP> <portas>")
        print(f"{Fore.YELLOW}Exemplos:")
        print(f"  python scanner.py 192.168.1.1 20-100")
        print(f"  python scanner.py google.com 80,443,8080")
        print(f"  python scanner.py 127.0.0.1 22,80,443,3306")
        sys.exit(1)
    
    # Pega argumentos
    target = sys.argv[1]
    ports_arg = sys.argv[2]
    
    # Valida IP
    try:
        # Resolve hostname se necessário
        ip = socket.gethostbyname(target)
        print(f"{Fore.CYAN}🌐 Resolvendo {target} -> {ip}")
    except socket.gaierror:
        print(f"{Fore.RED}❌ Erro: Não foi possível resolver o hostname: {target}")
        sys.exit(1)
    
    # Valida portas
    try:
        ports = validate_ports(ports_arg)
        if not ports or len(ports) > 65535:
            print(f"{Fore.RED}❌ Erro: Portas inválidas ou fora do intervalo (1-65535)")
            sys.exit(1)
    except ValueError:
        print(f"{Fore.RED}❌ Erro: Formato de portas inválido. Use: 20-100 ou 80,443,8080")
        sys.exit(1)
    
    # Executa o scanner
    scanner = AsyncPortScanner(timeout=1.5, max_concurrent=200)
    results = await scanner.scan_ports(ip, ports)
    
    # Salva resultados se encontrou algo
    if results:
        filename = f"scan_{ip}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        scanner.save_results(filename, ip, results)
        print(f"\n{Fore.GREEN}💾 Resultados salvos em: {filename}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️  Scan interrompido pelo usuário.")
    except Exception as e:
        print(f"{Fore.RED}❌ Erro inesperado: {e}")