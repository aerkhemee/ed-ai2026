# ED AI Organization Hybrid — v1.0.1 (Windows Local Server)

Энэ багц нь Windows 11 + Docker Desktop дээр локал сервер болгон ажиллуулахад зориулагдсан. Энэ нь Phase 1 суурь бөгөөд production бүрэн систем биш.

## Яагаад v1.0.0 ZIP ажиллахгүй байж болох байсан бэ?
- Өмнөх `setup.ps1` нь Windows PowerShell 5.1 дээр дэмжигдэхгүй байж болох .NET RNG static overload ашиглаж байсан.
- Шинэ `setup.ps1` нь Windows PowerShell 5.1 болон PowerShell 7-д нийцтэй random secret үүсгэнэ.
- `run.ps1` Docker Engine ажиллаж байгаа эсэхийг шалгаж, контейнеруудыг асаагаад Web/API health шалгана.
- Нэмэлт `stop.ps1`, `logs.ps1`, `backup.ps1` скриптүүд нэмэгдсэн.

## PowerShell 5.1 compatibility (v1.0.2)\n\nAll PowerShell scripts use ASCII-only text to avoid Windows PowerShell 5.1 parsing errors caused by UTF-8 text without a BOM.\n\n## 1. Шаардлага
- Windows 11 64-bit
- Docker Desktop for Windows (WSL2 backend асаалттай)
- Virtualization BIOS/UEFI дээр enabled
- 20 GB-аас багагүй сул дискний зай (анхны image таталт, build-д)
- RAM 32 GB санал болгож буй эхний туршилтын орчин
- Компьютерийг асаалттай байлгах; унтсан/унтраасан үед серверт хандах боломжгүй

Docker Desktop: https://www.docker.com/products/docker-desktop/

## 2. Суулгах
1. ZIP-ийг бүрэн задлана.
2. `ED_AI_Organization_Hybrid_v1.0.1` хавтсыг нээнэ.
3. Docker Desktop-ийг нээгээд Engine "Running" болтол хүлээнэ.
4. PowerShell нээгээд тухайн хавтас руу орно.
5. Дараах командыг ажиллуулна:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
.\run.ps1
```

Web: http://localhost:3000
API health: http://localhost:8000/health
API docs: http://localhost:8000/docs

Анхны Docker build үед интернет шаардлагатай. Дараа нь татагдсан image-үүд локал дээр байна.

## 3. Ажиллуулах / зогсоох / лог / backup
```powershell
.\run.ps1       # асаах
.\stop.ps1      # зогсоох; өгөгдлийн volume устгахгүй
.\logs.ps1      # логийг дагах
.\backup.ps1    # PostgreSQL dump backups/ хавтсанд
docker compose ps
```

`docker compose down -v` командыг ажиллуулж болохгүй: энэ нь өгөгдлийн volume-уудыг устгана.

## 4. Эхний администратор
Swagger docs: http://localhost:8000/docs
`POST /api/v1/auth/register`:
```json
{
  "email": "admin@example.com",
  "full_name": "System Administrator",
  "password": "ChangeThisToA-Long-Unique-Password"
}
```
12-оос дээш тэмдэгттэй өөрийн нууц үг ашиглана. Энэ endpoint зөвхөн эхний хэрэглэгчид админ эрх өгнө. Дараагийн хэрэглэгчдийг админ эрхээр `/api/v1/organization/users` endpoint-оор үүсгэнэ. API docs хөгжүүлэлтийн тохиргоонд харагдана.

## 5. Одоогийн Phase 1 хамрах хүрээ
- FastAPI API, PostgreSQL 16, Redis 7 контейнер.
- Эхний админ bootstrap, JWT login, хэрэглэгч/хэлтэс/ажлын үндсэн endpoint.
- Ажил, явц, хугацаа, token input/output талбар, үр дүнгийн хадгалалтын API.
- Эрүүл мэнд болон карьерын үндсэн API.
- UI нь одоогоор demo/local state ашиглаж байгаа; API-тай бүрэн холбогдсон UI биш.
- Redis нь бэлэн контейнер боловч worker queue consumer хараахан байхгүй.
- OpenAI API, Ollama, AI Router, бодит token metering одоогоор холбогдоогүй.
- Production migration (Alembic), HTTPS reverse proxy, RBAC-ийн нарийвчилсан шалгалт, backup restore test, load/security test шаардагдана.

## 6. LAN/VPN
Одоогийн default тохиргоо localhost-д зориулагдсан. LAN/VPN хэрэглэгчдэд нээхээс өмнө:
- `.env` дотор `FRONTEND_ORIGIN` болон `NEXT_PUBLIC_API_BASE_URL`-ийг серверийн VPN/LAN DNS/IP-д тохируулна.
- `docker-compose.yml` доторх API publish binding болон Windows Firewall дүрмийг байгууллагын VPN subnet-д хязгаарлана.
- VPN (WireGuard)-ийн peer ACL тохируулна.
- PostgreSQL 5432 болон Redis 6379 портыг хэрэглэгчийн сүлжээнд нээхгүй.
- HTTPS reverse proxy болон нэвтрэлтийн хамгаалалт тохируулсны дараа олон хэрэглэгчид ашиглуулна.

Энэ багц нь VPN/firewall-г автоматаар тохируулахгүй.

## 7. Алдаа гарвал
```powershell
docker compose ps
docker compose logs --tail=200
docker compose config
```
Docker Desktop Engine ассан эсэх, WSL2 virtualization, дискний сул зай, 3000/8000 портууд эзлэгдсэн эсэхийг шалгана.

## 8. Security
- `.env`-ийг бусдад илгээхгүй, Git-д commit хийхгүй.
- `POSTGRES_PASSWORD`, `JWT_SECRET`-ийг хуваалцахгүй.
- Production хэрэглээнд оруулахын өмнө HTTPS, VPN ACL, role policy, backup restore, security review, load test заавал хийнэ.
