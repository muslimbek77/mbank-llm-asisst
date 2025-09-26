# Bank Ma'lumotlari Tahlil Yordamchisi

Sun’iy intellekt asosida ishlaydigan bank tizimlari uchun ma’lumotlar tahlilchisi. Oddiy til so‘rovlarini SQL ga aylantiradi va natijalarni jadval hamda diagrammalar bilan Excel hisobotlarga eksport qiladi. Ikki tilda (O‘zbekcha/Inglizcha) ishlaydi va zamonaviy veb interfeysga ega.

## 🚀 Xususiyatlar

* Zamonaviy veb interfeys (O‘zbekcha/Inglizcha, qorong‘i tema)
* Oddiy tildan SQL so‘rov yaratish
* Excel hisobotlar (jadval + diagramma bilan)
* CLI va REST API orqali foydalanish
* Docker va mahalliy ishga tushirish imkoniyati

## 🛠️ O‘rnatish

1. Kutubxonalarni o‘rnatish:

   ```bash
   uv sync
   ```
2. Veb serverni ishga tushirish:

   ```bash
   source .pythonlibs/bin/activate
   python api.py
   ```
3. Kirish:

   * Veb interfeys: [http://localhost:5000](http://localhost:5000)
   * API hujjatlar: [http://localhost:5000/docs](http://localhost:5000/docs)
   * Demo server: [http://pytech.uz](http://pytech.uz)

## 💻 Foydalanish

* **Veb interfeys**: tilda so‘rov yozing → SQL yaratilsin → Excel yuklab oling
* **CLI**:

  ```bash
  python main.py --interactive
  ```
* So‘rov namunasi:

  * O‘zbekcha: `2024 yil iyun oyida Toshkent viloyati tranzaksiyalari`
  * Inglizcha: `Show total transactions for June 2024 in Tashkent region`

## 📈 Excel Hisobotlar

Har bir so‘rov avtomatik uch varaqli Excel fayl yaratadi:

1. So‘rov natijalari
2. Diagrammalar
3. Xulosa va tahlil

## 🐳 Docker

```bash
docker-compose up --build
```

## 🏗️ Arxitektura

* `api.py` – FastAPI server
* `sql_generator.py` – tabiiy til → SQL
* `query_executor.py` – so‘rov bajarish
* `excel_exporter.py` – Excel hisobot

❓ Demo havolani README’da **doimiy ishlaydigan public server** sifatida qoldirmoqchimisiz yoki faqat test uchun vaqtincha qo‘shaylikmi?
