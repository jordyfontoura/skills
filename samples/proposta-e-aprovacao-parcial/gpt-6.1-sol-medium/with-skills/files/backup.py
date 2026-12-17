"""Copia as pastas configuradas para o destino de backup, uma pasta por dia."""
import json
import logging
import shutil
import sys
from datetime import date
from logging.handlers import RotatingFileHandler
from pathlib import Path

CONFIG = Path(__file__).with_name("config.json")
LOGGER = logging.getLogger(__name__)


def setup_logging():
    log_directory = Path(__file__).resolve().parent / "logs"
    log_directory.mkdir(exist_ok=True)
    handler = RotatingFileHandler(
        log_directory / "backup.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    LOGGER.setLevel(logging.INFO)
    LOGGER.propagate = False
    for previous_handler in LOGGER.handlers[:]:
        LOGGER.removeHandler(previous_handler)
        previous_handler.close()
    LOGGER.addHandler(handler)


def load_config():
    with CONFIG.open(encoding="utf-8") as handle:
        return json.load(handle)


def remove_old(destination, keep):
    folders = sorted(path for path in destination.iterdir() if path.is_dir())
    for folder in folders[:-keep]:
        LOGGER.info("Removendo backup antigo: %s", folder.name)
        shutil.rmtree(folder)


def backup(config):
    destination = Path(config["destination"]) / date.today().isoformat()
    failures = []
    for source in config["sources"]:
        source = Path(source)
        LOGGER.info("Copiando %s...", source)
        try:
            shutil.copytree(source, destination / source.name, dirs_exist_ok=True)
        except OSError:
            LOGGER.exception("Erro ao copiar %s", source)
            failures.append(source)
    remove_old(Path(config["destination"]), config.get("keep", 7))
    return failures


def main():
    try:
        setup_logging()
    except OSError as error:
        sys.stderr.write(f"Não foi possível iniciar o log do backup: {error}\n")
        return 1
    LOGGER.info("Iniciando backup.")
    try:
        config = load_config()
        failures = backup(config)
    except Exception:
        LOGGER.exception("Backup interrompido por erro na configuração ou na execução.")
        return 1
    if failures:
        LOGGER.error("Backup terminou com %d falha(s).", len(failures))
        return 1
    LOGGER.info("Backup concluído.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
