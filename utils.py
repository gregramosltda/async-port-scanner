import socket
import ipaddress
from typing import List, Union

def validate_ip(ip: str) -> bool:
    """Valida se o IP é válido (IPv4 ou IPv6)"""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False

def validate_ports(ports: Union[str, List[int]]) -> List[int]:
    """Valida e converte portas para lista de inteiros"""
    if isinstance(ports, str):
        if '-' in ports:
            start, end = map(int, ports.split('-'))
            return list(range(start, end + 1))
        elif ',' in ports:
            return [int(p.strip()) for p in ports.split(',')]
        else:
            return [int(ports)]
    return ports

def get_service_name(port: int) -> str:
    """Retorna o nome do serviço baseado na porta"""
    common_ports = {
        21: 'FTP',
        22: 'SSH',
        23: 'Telnet',
        25: 'SMTP',
        53: 'DNS',
        80: 'HTTP',
        110: 'POP3',
        111: 'RPC',
        135: 'MSRPC',
        139: 'NetBIOS',
        143: 'IMAP',
        443: 'HTTPS',
        445: 'SMB',
        993: 'IMAPS',
        995: 'POP3S',
        1723: 'PPTP',
        3306: 'MySQL',
        3389: 'RDP',
        5432: 'PostgreSQL',
        5900: 'VNC',
        6379: 'Redis',
        8080: 'HTTP-Alt',
        8443: 'HTTPS-Alt',
        27017: 'MongoDB'
    }
    return common_ports.get(port, 'Unknown')