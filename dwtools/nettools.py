"""IP / domain lookup using the stdlib socket module."""
import ipaddress
import socket


def lookup(host: str) -> dict:
    """Resolve a domain to its IPs, or reverse-lookup an IP address."""
    host = host.strip()
    result = {"host": host, "ips": [], "hostname": None, "aliases": []}
    try:
        ipaddress.ip_address(host)  # it is an IP -> reverse lookup
        result["ips"] = [host]
        try:
            name, aliases, _ = socket.gethostbyaddr(host)
            result["hostname"] = name
            result["aliases"] = aliases
        except socket.herror:
            result["hostname"] = None
        return result
    except ValueError:
        pass  # not an IP, treat as domain
    name, aliases, ips = socket.gethostbyname_ex(host)
    result["hostname"] = name
    result["aliases"] = aliases
    result["ips"] = ips
    return result


def local_ip() -> str:
    """Best-effort local network IP (no traffic is actually sent)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def check_port(host: str, port: int, timeout: float = 3.0) -> bool:
    """True if a TCP connection to host:port succeeds."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False
