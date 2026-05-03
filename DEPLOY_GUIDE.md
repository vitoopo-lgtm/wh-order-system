# 📦 คู่มือ Deploy ระบบสั่งสินค้าสาขา บน Render.com (ฟรี)

## สิ่งที่ต้องใช้
- Email สำหรับสมัคร (ใช้ Gmail ได้)
- ไฟล์ในโฟลเดอร์ `wh-order-app` ทั้งหมด

---

## ขั้นตอนที่ 1 — สมัคร GitHub (ฟรี)

1. เปิด https://github.com → คลิก **Sign up**
2. กรอก email, password, username
3. ยืนยัน email

---

## ขั้นตอนที่ 2 — อัปโหลดโค้ดขึ้น GitHub

1. Login GitHub → คลิก **+** ด้านบนขวา → **New repository**
2. ตั้งชื่อ: `wh-order-system` → คลิก **Create repository**
3. คลิก **uploading an existing file**
4. ลากไฟล์ทั้งหมดจากโฟลเดอร์ `wh-order-app` ขึ้น (รวม templates/ ด้วย)
5. คลิก **Commit changes**

---

## ขั้นตอนที่ 3 — Deploy บน Render.com

1. เปิด https://render.com → คลิก **Get Started** → Sign in ด้วย GitHub
2. คลิก **New +** → **Web Service**
3. เลือก repository `wh-order-system`
4. ตั้งค่าดังนี้:
   - **Name**: wh-order-system
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free
5. เพิ่ม Environment Variable:
   - `ADMIN_PASSWORD` = รหัสผ่านที่ต้องการ (เช่น `admin1234`)
6. คลิก **Deploy Web Service**
7. รอ 2-3 นาที จะได้ URL เช่น `https://wh-order-system.onrender.com`

---

## ✅ เสร็จแล้ว!

- แชร์ URL ให้ทุกสาขา เข้าใช้งานได้ทุกที่
- Admin login: ใช้รหัสผ่านที่ตั้งใน ADMIN_PASSWORD

## ⚠️ หมายเหตุ Render Free Tier

- แอปจะ "หลับ" หลังจากไม่มีการใช้งาน 15 นาที
- ครั้งแรกที่เข้าหลังจากหลับ ต้องรอ ~30 วินาที
- ถ้าต้องการให้ทำงานตลอดเวลา ต้องอัปเกรดเป็น Starter ($7/เดือน)

---

## 🔐 รหัสผ่าน Admin เริ่มต้น

`admin1234`

(แนะนำให้เปลี่ยนใน Environment Variable ก่อน deploy)
