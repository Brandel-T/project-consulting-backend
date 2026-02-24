# 📦 Azure Consulting Project - Customer Data Platform

Repo für das Azure Consulting Project im Studiengang DEC

**Projektziel:**
Entwicklung einer Azure Plattform mit dem Ziel gesicherte Endpoints zur Verfügung zu stellen, damit Request von einer Beispielanwendung empfangen werden können und diese Daten mittels eines analytischen Azure-Services verarbeitet und mit simulierten Endanwendungen Systeme in Echtzeit synchronisiert werden können. ​

Gesamte Infrastruktur ist über Terraform übergreifend reporduzierbard und deplyomentfähig. Weiterhin ist es das Ziel, mittels Referenzlisten diese Plattform konfigurierbar zu gestalten (d.h. Endpoints, Workflows & sonstige Services) sollen dynamisch geladen werden können.

## ⚙️ Setup & Installation

### Git repo

Clone the repo using the following command:

```bash
# Repository klonen
git clone https://DEC-Azure@dev.azure.com/DEC-Azure/DEC-Azure/_git/DEC-Azure
```

> ⚠️ Das Root-Verzeichnis des Projekts heißt `DEC-Azure`. Von dort müssen die Git-Befehle immer ausgeführt werden.

### 🛑 Environment variables

Erstelle dir unter dem Verzeichnis `terraform_deployment` eine Datei `terraform.tfvars` (Dies machst du nur einmal). Kopiere den Inhalt von `terraform.tfvars.example` darüber und ersetze die Werte der da definierten Variablen (`subscription_id`, `keyvault_pw`, ...) durch gültige Werte.

`terraform.tfvars.example` spielt die Rolle einer Vorlage-Datei, welche darstellt, wie die für jeden Entwickler lokale Datei `terraform.tfvars` aussehen soll.

Diese Variablen sind für die Ausführung des Terraform-Codes erforderlich.

## 👨‍💻 Development

Der Terraform-Code befindet sich aktuel unter `./terraform_deployment`. Deswegen muss man die Terraform-Befehle (`terraform apply`, etc.) immer von diesem Verzeichnis ausführen.

Um in dieses Verzeichnis zu wechseln, kann man diesen folgenden Befehl im Terminal ausführen:

```sh
cd path/to/terraform_deployment
```

Dabei muss man `path/to/terraform_deployment` durch den richtigen Pfad zu diesem Ordner ersetzen.

Initialisie die Terraform-Umgebung mit:

```sh
terraform init
```

In Azure einloggen

```sh
az login --use-device-code
```

Kopiere den in der Konsole angezeigten Code und klicke auf Login-Link. Du wirst in deinen Browser umgeleitet, wo du dich mit Hilfe dieses Codes zu Azure anmelden wirst. Wähle eine **Subscription** aus, falls du mehrere hast.

## Architecture: Services

- [x] API management
- [x] Azure Function
- [x] Managed identities
- [x] DB
- [x] Key Vault
- [x] Azure Data Factory
- [x] App Service (PaaS Application for frontend app)

![Project Infrastructure](/doc/infra.png)
