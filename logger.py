import logging

logging.basicConfig(
    format="[LINE:%(lineno)d]# %(levelname)-8s [%(asctime)s]  %(message)s",
    level=logging.NOTSET,
)

logger = logging.getLogger("DNS-SOCKS5-Proxy")
