# ED AI Organization Hybrid — Phase 1 хэрэгжүүлэлт

## Баталгаажсан орчин
- Host: одоогийн Windows PC, Intel Core i5 10-р үе, RAM 32 GB, RTX 2060 6 GB.
- Pilot хэрэглэгч: 10–20 (энэ нь API/DB pilot зорилт; бодит concurrency test шаардлагатай).
- Хандалт: LAN + VPN; public internet port forwarding хийхгүй.
- Phase 1: FastAPI, PostgreSQL, authentication, departments, users, task CRUD, RBAC суурь.

## BOM — одоогийн PC-г ашиглах
| Бүрэлдэхүүн | Одоо байгаа | Нэмэх/зөвлөмж |
|---|---|---|
| CPU | Intel Core i5 10th gen | Одоогоор ашиглана; өндөр зэрэгцээ AI inference хийхгүй |
| RAM | 32 GB | Pilot-д эхэлж болно; Docker/DB/Next/Ollama зэрэгцэхэд RAM мониторинг хийнэ |
| GPU | RTX 2060 6 GB | Демо болон жижиг quantized local model; том model serving хийхэд тохиромжгүй |
| System disk | Тодорхойгүй | 1 TB NVMe SSD санал болгоно |
| Data disk | Тодорхойгүй | 2 TB SSD/NVMe эсвэл NAS share; DB backup тусдаа байх |
| UPS | Байхгүй/тодорхойгүй | 1000–1500 VA line-interactive UPS санал болгоно |
| Network | Тодорхойгүй | Gigabit Ethernet, Cat6; серверийг Wi-Fi биш кабелиар холбоно |
| Backup | Тодорхойгүй | NAS эсвэл шифрлэсэн offsite backup; өдөр бүр + долоо хоног бүр |
| Router/Firewall | Одоогийн төхөөрөмж | WireGuard VPN-capable router/firewall; inbound WAN port forwarding хийхгүй |

Энэ PC нь 10–20 хэрэглэгчийн хөнгөн web/DB pilot-д эхлэх цэг. RTX 2060 6GB нь Local AI concurrency-г хязгаарлана. 10–20 хэрэглэгч зэрэг ажиллах баталгааг зөвхөн load test-ээр тогтооно.

## Сүлжээний схем

```mermaid
flowchart TD
  U[Office PCs / Mobile] --> SW[Gigabit Switch]
  R[Remote Staff] --> VPN[WireGuard VPN]
  VPN --> FW[Router / Firewall]
  SW --> FW
  FW --> HOST[Windows Host PC]
  HOST --> WEB[Next.js :3000]
  HOST --> API[FastAPI :8000]
  API --> DB[(PostgreSQL :5432 internal)]
  API --> REDIS[(Redis internal)]
  API --> STORE[Local / NAS File Storage]
  API -. future Phase 4 .-> OAI[OpenAI API outbound HTTPS]
  API -. future Phase 4 .-> OLLAMA[Ollama local runtime]
```

Security rule: PostgreSQL болон Redis-ийг LAN/WAN-д publish хийхгүй. Web/API-д зөвхөн дотоод LAN/VPN хүрэх боломж олгоно. WAN дээр 3000/8000/5432/6379 port forwarding хийхгүй.

## Docker service architecture
- `web`: Next.js standalone production container.
- `api`: FastAPI + SQLAlchemy API.
- `db`: PostgreSQL 16, persistent named volume.
- `redis`: Redis 7 persistence enabled; Phase 2/3 worker queue-д бэлэн, одоогоор бизнес queue ашиглаагүй.
- DB порт зөвхөн host loopback дээр bind хийгдэнэ.

## Windows 11 суулгалт
1. Docker Desktop (WSL2 backend) суулгана.
2. PowerShell-ийг project root дээр нээнэ.
3. `./setup.ps1` ажиллуулж `.env` үүсгэнэ.
4. `docker compose up --build -d` ажиллуулна.
5. `http://localhost:3000` веб, `http://localhost:8000/health` API health шалгана.
6. Эхний администраторыг `/api/v1/auth/register` endpoint-оор нэг удаа үүсгэнэ. Эхний хэрэглэгч автоматаар `admin` role авна; цаашдын нээлттэй бүртгэл хаалттай.
7. Admin bearer token-оор `/api/v1/organization/departments`, `/api/v1/organization/users` endpoint-уудыг ашиглана.

## API Phase 1
- `POST /api/v1/auth/register` — зөвхөн эхний админ bootstrap.
- `POST /api/v1/auth/login` — JWT access token.
- `GET /api/v1/auth/me` — current user.
- `GET/POST /api/v1/organization/departments` — admin create, authenticated list.
- `GET/POST /api/v1/organization/users` — admin only.
- `GET/POST /api/v1/tasks` — өөрийн task, admin бүх task.
- `PATCH/DELETE /api/v1/tasks/{id}` — owner/admin.
- `GET/POST /api/v1/health-entries`, `GET/POST /api/v1/career-goals` — хэрэглэгчийн хувийн өгөгдөл.

## Phase 1-ийн хязгаар
Одоогийн frontend demo нь API руу бүрэн шилжээгүй, localStorage ашигласан хэвээр. Backend API-г бие даан ажиллуулж болно. Дараагийн integration ажлаар frontend login/session болон task/organization дэлгэцүүдийг API-тай холбох ёстой. SQLAlchemy `create_all` нь development convenience; production migration-д Alembic нэвтрүүлэх шаардлагатай. AI Router, OpenAI usage, Ollama agent runtime, workflow worker, SSO, automated backups, monitoring нь дараагийн үе шат.

## Operational checklist
- `.env`-ийг Git-д оруулахгүй.
- Windows Firewall дээр 3000/8000-г зөвхөн Private/VPN profile болон зөвшөөрсөн subnet-д нээх.
- Docker daemon болон PC-д автомат асаалт тохируулах.
- UPS shutdown policy тохируулах.
- Өдөр тутмын backup болон restore drill хэрэгжүүлэх.
- VPN account бүрт MFA ашиглах боломжтой бол идэвхжүүлэх.
- 10–20 хэрэглэгчийн ачааллын тест хийхээс өмнө production гэж зарлахгүй.
