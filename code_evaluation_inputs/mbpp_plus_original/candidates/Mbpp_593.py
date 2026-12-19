from functools import reduce

def removezero_ip(ip):
    octets = ip.split(".")
    return ".".join(octet if octet != "0" else str(int(octet[1:])) if octet.startswith("0") else octet for octet in octets)

assert removezero_ip("216.08.094.196") == '216.8.94.196'
