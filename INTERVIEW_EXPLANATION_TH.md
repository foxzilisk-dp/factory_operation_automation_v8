# คำอธิบายโปรเจกต์ V8

โปรเจกต์นี้คือ Factory Operation & Automation Prototype

ไม่ใช่ MES จริง
ไม่ใช่ PLC จริง
ไม่ใช่ระบบ production-ready

แต่ใช้โชว์ว่า:
- เข้าใจ flow โรงงาน
- เข้าใจ automation station
- เข้าใจ traceability
- เข้าใจ WBS / bottleneck / recovery plan
- เข้าใจ risk / escalation / control change
- ใช้ basic Python + basic SQL สร้าง prototype ได้

## จุดโชว์สำคัญ

1. Today Factory Control
ดูภาพรวมวันนี้ว่าไลน์รันได้ไหม

2. Project / Program Control
ดู RFQ/NPI, material, WBS, recovery plan

3. Automation / Machine Control
จำลอง signal, machine state, alarm, downtime

4. Traceability / Quality Control
scan barcode, check duplicate, tester value, PASS/FAIL, REWORK, HOLD

5. Camera / OCR / Vision
จำลองภาพกล้องและ OCR ตรวจ label

6. Risk / Escalation / Control Change
เก็บ risk, issue, escalation, customer/material/supplier change

7. Reporting / Analytics
ดู log และ export CSV
