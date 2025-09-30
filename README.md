# Teams Action Copilot

Microsoft Teams toplantı transkriptlerinden (VTT/DOCX) aksiyon maddeleri ve kararları otomatik çıkaran, modern bir FastAPI + Next.js uygulaması. Kanıta dayalı guardrail, NER zenginleştirme, gelişmiş analitikler ve profesyonel DOCX/CSV dışa aktarım ile uçtan uca çözümdür.

## Neler Sunar?
- Aksiyon maddeleri: Sorumlu (Owner), Son tarih (Due), Öncelik (Priority)
- Kararlar (Decision) ve ilgili paydaşlar
- Kanıt + zaman damgası zorunluluğu (guardrail)
- DOCX/CSV dışa aktarım ve gelişmiş filtreleme
- İleri seviye analitik: başarı oranı, dağılımlar, dil karışımı, toplantı verimliliği

## Ekran Görüntüleri
Uygulamadan bazı görüntüler:

![Screen 1](image/Screen-1.png)
![Screen 2](image/Screen-2.png)
![Screen 3](image/Screen-3.png)
![Screen 4](image/Screen-4.png)
![Screen 5](image/Screen-5.png)
![Screen 6](image/Screen-6.png)

## Veri Seti (Kaggle)
Projeye ilişkin anonimleştirilmiş örnek veri setine buradan ulaşabilirsiniz: [Kaggle Dataset: Teams Meeting Transcripts](https://www.kaggle.com/datasets/yusufayta/teams-meeting-transcripts)

## Mimarî
- Backend: FastAPI (Python)
  - `core/parser.py`: VTT/DOCX ayrıştırma → `{ts, speaker, text, line}`
  - `core/heuristics.py`: TR/EN ipuçlarıyla aksiyon/karar adayları
  - `core/guardrail.py`: kanıt + timestamp kalite kuralı
  - `core/redact.py`: PII maskesi (e-posta/telefon)
  - `core/export.py`: DOCX/CSV dışa aktarım, filtreleme
  - `core/analytics.py`: ileri analitikler (verimlilik, duygu vb.)
  - `ml/predict.py`: hafif model skorlaması (opsiyonel)
- Frontend: Next.js 15 (React 19, TypeScript, Tailwind CSS)
  - Drag & drop yükleme veya metin yapıştırma
  - Sonuç sekmeleri: Overview, Actions, Decisions, Flagged, Advanced
  - Gelişmiş export modalı (öncelik/sahip/zaman/güven eşiği)

## Hızlı Başlangıç

### 1) Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# API Dokümanı: http://localhost:8000/api/docs
```

### 2) Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
# Uygulama: http://localhost:3000
```

Varsayılan olarak frontend, backend’e `http://localhost:8000` üzerinden bağlanır.

## Yapılandırma (Önerilen)
Üretim veya farklı ortamlar için API URL’ini env değişkenine taşımanız önerilir:

1. Frontend’te `NEXT_PUBLIC_API_URL` kullanın (örn. `http://localhost:8000`).
2. `process.env.NEXT_PUBLIC_API_URL` üzerinden `fetch` çağrılarına uygulayın.
3. `.env.local` dosyasını versiyon kontrolüne dahil etmeyin (repo `.gitignore` ile zaten hariç tutar).

Örnek `.env.example` (Frontend):
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## API Uç Noktaları (Özet)
- `GET /api/health`: Sistem durumu
- `POST /api/analyze`:
  - `multipart/form-data` ile `file` (.vtt/.docx) veya `text`
  - `use_model` (bool), `pii_redaction` (bool)
  - Dönenler: `summary`, `actions`, `decisions`, `flagged_actions`, `analytics`, `advanced_analytics`, `processing_info`
- `POST /api/export/options`: Veriye göre filtre seçenekleri
- `POST /api/export/docx`: DOCX indirme (filtrelerle)
- `POST /api/export/csv`: CSV indirme (filtrelerle)

## Model (Opsiyonel)
- Hafif metin sınıflandırıcı: TF‑IDF + Logistic Regression
- Eğitim verisi: `backend/examples/label.csv` (repo `.gitignore` ile hariç tutulur; PII riski)

Eğitim (opsiyonel):
```bash
cd backend
python ml/train.py
# Çıktı: ml/model.pkl (repo dışında tutulur)
```

## Güvenlik ve Gizlilik
- Guardrail: kanıt + timestamp olmayanlar flag’lenir.
- PII Redaction: e‑posta/telefon maskelenebilir.
- Büyük/özel dosyalar `.gitignore` ile dışarıda (ml modelleri, örnek veri, env, node_modules, venv vb.).

## Proje Yapısı (Kısa)
```
backend/
  core/ (parser, heuristics, guardrail, redact, export, analytics, utils)
  ml/ (train, predict, model.pkl)
  main.py
frontend/
  src/app/ (page, layout)
  src/components/ (...)
image/ (Screen-1..6.png)
```

## Teknik Yığın
- Backend: FastAPI, Uvicorn, pandas, numpy, scikit‑learn, python‑docx, spaCy
- Frontend: Next.js 15, React 19, TypeScript, Tailwind CSS v4, Framer Motion, Headless UI, Heroicons

## Yol Haritası (Öneri)
- Ortam değişkeniyle API URL’inin parametrik hale getirilmesi (ENV)
- Docker ile dağıtım
- Kimlik doğrulama ve kalıcı depolama
- Rate limiting ve önbellekleme

---

Microsoft stajlarıyla edindiğimiz kurumsal pratikleri temel alan, üretim‑hazır bir toplantı asistanıdır. Soruların varsa Issue açmaktan çekinme!
