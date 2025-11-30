from pathlib import Path


def load_data(path: Path) -> dict:
    """
    Basit ve sağlam bir parser:
    data.yml içinden sadece şu alanları çeker:
    - server_name
    - document_root
    - server_admin
    - directory

    YAML kütüphanesi kullanmıyoruz; satır satır okuyup gerekenleri alıyoruz.
    Birden fazla vhost destekler.
    """
    vhosts = []
    current = None

    if not path.exists():
        # data.yml yoksa boş liste dönder; main içinde default dolduracağız
        return {"vhosts": []}

    with path.open(encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            # En üstteki "vhosts:" satırını ve sadece "-" olan satırları atla
            if line == "vhosts:" or (line == "-" or line == "- vhosts:"):
                continue

            # YAML listesinde "- " ile başlayan satırlar olabilir; onları sadeleştir
            if line.startswith("- "):
                # Örn: "- server_name: www.domain.tld"
                line = line[2:].strip()
                # Yeni bir blok başlıyor demektir
                if current:
                    vhosts.append(current)
                current = {}

            if ":" not in line:
                continue

            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()

            if key == "server_name":
                # Yeni bir vhost'ın başlangıcı olabilir
                if current:
                    vhosts.append(current)
                current = {}

            if key in {"server_name", "document_root", "server_admin", "directory"}:
                if current is None:
                    current = {}
                current[key] = value

        # Döngü bittikten sonra son vhost'u ekle
        if current:
            vhosts.append(current)

    return {"vhosts": vhosts}


def render_conf(data: dict) -> str:
    """
    Jinja2 kullanmadan, tamamen standart kütüphane ile
    Apache VirtualHost bloklarını üretir.
    """
    blocks = []
    for v in data.get("vhosts", []):
        server_name = v.get("server_name", "")
        document_root = v.get("document_root", "")
        server_admin = v.get("server_admin", "")
        directory = v.get("directory", "")

        block = f"""<VirtualHost *:80>
  ServerName {server_name}
  DocumentRoot {document_root}
  ServerAdmin {server_admin}
  <Directory "{directory}">
     AllowOverride All
     Options Indexes FollowSymLinks
     Order allow,deny
     Allow from all
  </Directory>
</VirtualHost>"""
        blocks.append(block)

    return "\n\n".join(blocks)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    data_file = base_dir / "data.yml"

    data = load_data(data_file)

    rendered = render_conf(data)

    output_path = base_dir / "vhosts.conf"
    output_path.write_text(rendered + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
