from datetime import datetime, date
import random
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st
from PIL import Image
import matplotlib.pyplot as plt


# -----------------------------
# Basic setup
# -----------------------------

st.set_page_config(page_title="Factory Operation & Automation V8", layout="wide")

DB_FILE = "factory_operation_automation_v8.db"
IMAGE_FOLDER = Path("sample_images")


st.markdown("""
<style>
.block-container { padding-top: 0.7rem; padding-bottom: 1rem; }
.big-card {
    padding: 10px; border-radius: 12px; text-align: center;
    font-size: 20px; font-weight: bold; margin-bottom: 6px;
}
.pass-card { background-color: #d1fae5; color: #065f46; }
.fail-card { background-color: #fee2e2; color: #991b1b; }
.warn-card { background-color: #fef3c7; color: #92400e; }
.info-card { background-color: #dbeafe; color: #1e40af; }
.grey-card { background-color: #e5e7eb; color: #111827; }
.signal-on {
    background-color: #d1fae5; color: #065f46; padding: 6px;
    border-radius: 8px; font-weight: bold; text-align: center;
}
.signal-off {
    background-color: #e5e7eb; color: #374151; padding: 6px;
    border-radius: 8px; font-weight: bold; text-align: center;
}
.thai-note {
    background-color: #f8fafc; border-left: 4px solid #64748b;
    padding: 8px; border-radius: 6px; margin-bottom: 8px; font-size: 14px;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Database helper
# -----------------------------

def connect_db():
    """Open SQLite database."""
    return sqlite3.connect(DB_FILE)


def run_sql(sql, params=()):
    """Run SQL command for CREATE, INSERT, UPDATE."""
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    conn.close()


def read_sql(sql, params=()):
    """Read SQL data and return DataFrame."""
    conn = connect_db()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


# -----------------------------
# Tables
# -----------------------------

def create_tables():
    """Create all tables."""
    run_sql("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code TEXT UNIQUE,
            product_type TEXT,
            target_qty INTEGER,
            target_date TEXT,
            npi_status TEXT,
            owner TEXT,
            risk_level TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code TEXT,
            material_name TEXT,
            required_qty INTEGER,
            received_qty INTEGER,
            eta_date TEXT,
            status TEXT,
            source_type TEXT,
            impact_process TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS wbs_weekly (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code TEXT,
            scenario_name TEXT,
            process_name TEXT,
            sub_work TEXT,
            dependency TEXT,
            week_no INTEGER,
            plan_qty INTEGER,
            actual_qty INTEGER,
            capacity_qty INTEGER,
            critical_flag TEXT,
            risk_note TEXT,
            status TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS station_event (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT,
            station_state TEXT,
            dut_present INTEGER,
            clamp_closed INTEGER,
            start_button INTEGER,
            emergency_stop INTEGER,
            safety_door INTEGER,
            air_pressure INTEGER,
            scanner_ready INTEGER,
            tower_light TEXT,
            buzzer INTEGER,
            cycle_time_sec REAL,
            result TEXT,
            message TEXT,
            created_at TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS downtime_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT,
            reason TEXT,
            start_time TEXT,
            end_time TEXT,
            duration_min REAL,
            status TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS alarm_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT,
            alarm_code TEXT,
            alarm_message TEXT,
            alarm_status TEXT,
            created_at TEXT,
            cleared_at TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS test_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            station TEXT,
            operator TEXT,
            shift TEXT,
            machine_id TEXT,
            fixture_id TEXT,
            barcode TEXT,
            part_no TEXT,
            lot TEXT,
            serial TEXT UNIQUE,
            voltage REAL,
            current REAL,
            clock REAL,
            result TEXT,
            defect_code TEXT,
            rework_flag TEXT,
            retest_count INTEGER,
            message TEXT,
            created_at TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS risk_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_no TEXT UNIQUE,
            project_code TEXT,
            category TEXT,
            description TEXT,
            impact TEXT,
            action TEXT,
            owner TEXT,
            status TEXT,
            escalation_required TEXT,
            escalation_level TEXT,
            escalation_reason TEXT,
            shipment_impact TEXT,
            opened_at TEXT,
            updated_at TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS control_change (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            change_no TEXT UNIQUE,
            project_code TEXT,
            change_type TEXT,
            description TEXT,
            reason TEXT,
            impact_area TEXT,
            action TEXT,
            owner TEXT,
            approval_status TEXT,
            escalation_required TEXT,
            updated_at TEXT
        )
    """)

    run_sql("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            area TEXT,
            item_ref TEXT,
            action TEXT,
            changed_by TEXT,
            changed_at TEXT
        )
    """)


def seed_data():
    """Add all demo cases one time."""
    existing = read_sql("SELECT * FROM projects")
    if len(existing) > 0:
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    projects = [
        ("PRJ-001", "PCB Assembly", 4968, "2026-05-04", "NPI Build", "PM", "High"),
        ("PRJ-002", "Cable Assembly", 2500, "2026-06-15", "Material Check", "PM", "Medium"),
        ("PRJ-003", "Final Product", 1200, "2026-07-10", "RFQ", "PM", "Low"),
    ]
    for row in projects:
        run_sql("""
            INSERT INTO projects
            (project_code, product_type, target_qty, target_date, npi_status, owner, risk_level)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, row)

    materials = [
        ("PRJ-001", "PCBA", 4968, 3500, "2026-02-06", "Partial", "Manual Demo", "SMT"),
        ("PRJ-001", "Housing", 4968, 4968, "2026-01-30", "Ready", "Manual Demo", "Injection"),
        ("PRJ-001", "Cable", 4968, 2000, "2026-02-12", "Risk", "Manual Demo", "Crimping"),
        ("PRJ-001", "Label", 4968, 4968, "2026-02-01", "Ready", "Manual Demo", "Packing"),
        ("PRJ-002", "Wire", 2500, 2500, "2026-03-01", "Ready", "Manual Demo", "Cutting"),
        ("PRJ-002", "Terminal", 2500, 1800, "2026-03-05", "Partial", "Manual Demo", "Crimping"),
        ("PRJ-003", "Special IC", 1200, 0, "2026-04-01", "Risk", "ERP Later", "SMT"),
    ]
    for row in materials:
        run_sql("""
            INSERT INTO materials
            (project_code, material_name, required_qty, received_qty, eta_date, status, source_type, impact_process)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, row)

    base_rows = [
        ("PRJ-001", "Base Plan", "Injection", "Mold setup", "Material ready", 1, 300, 280, 350, "Yes", "Mold setup controls housing output", "Gap"),
        ("PRJ-001", "Base Plan", "Injection", "Housing output", "Mold setup", 2, 800, 650, 800, "Yes", "Low output affects downstream", "Gap"),
        ("PRJ-001", "Base Plan", "Cable", "Wire cut", "Cable material ready", 2, 500, 300, 700, "Yes", "Material partial may stop crimping", "Gap"),
        ("PRJ-001", "Base Plan", "Cable", "Crimping", "Wire cut", 3, 800, 0, 700, "Yes", "Crimping bottleneck if wire cut late", "Open"),
        ("PRJ-001", "Base Plan", "SMT", "PCBA receive", "Supplier ETA", 2, 1000, 700, 600, "Yes", "PCBA ETA controls SMT start", "Gap"),
        ("PRJ-001", "Base Plan", "SMT", "SMT build", "PCBA receive", 3, 900, 200, 600, "Yes", "Main critical path", "Gap"),
        ("PRJ-001", "Base Plan", "Final Inspection", "Function test", "SMT build", 4, 700, 0, 500, "Yes", "Tester capacity risk", "Open"),
        ("PRJ-001", "Base Plan", "Packing", "Pack FG", "Final Inspection", 5, 2000, 0, 600, "No", "Waiting FG from inspection", "Open"),

        ("PRJ-001", "Recovery Plan", "Injection", "Housing output", "Mold setup", 2, 900, 650, 900, "Yes", "Add Saturday OT", "Gap"),
        ("PRJ-001", "Recovery Plan", "Cable", "Crimping", "Wire cut", 3, 900, 0, 900, "Yes", "Add manpower from low priority line", "Open"),
        ("PRJ-001", "Recovery Plan", "SMT", "SMT build", "PCBA receive", 3, 1000, 200, 900, "Yes", "Add extra shift", "Gap"),
        ("PRJ-001", "Recovery Plan", "Final Inspection", "Function test", "SMT build", 4, 900, 0, 700, "Yes", "Prepare backup tester", "Open"),
        ("PRJ-001", "Recovery Plan", "Packing", "Pack FG", "Final Inspection", 5, 2168, 0, 900, "No", "Pack after inspection output", "Open"),
    ]
    for row in base_rows:
        run_sql("""
            INSERT INTO wbs_weekly
            (project_code, scenario_name, process_name, sub_work, dependency, week_no, plan_qty, actual_qty,
             capacity_qty, critical_flag, risk_note, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row)

    # station events for demo modes
    demo_events = [
        ("STATION-1", "PASS", 1, 1, 1, 0, 1, 1, 1, "GREEN", 0, 9.5, "PASS", "Normal cycle", now),
        ("STATION-2", "FAIL", 1, 1, 1, 0, 1, 1, 1, "RED", 1, 13.2, "FAIL", "Tester unstable", now),
        ("STATION-3", "ERROR", 0, 0, 1, 0, 1, 1, 1, "YELLOW", 1, 0, "ERROR", "DUT not present", now),
    ]
    for row in demo_events:
        run_sql("""
            INSERT INTO station_event
            (station, station_state, dut_present, clamp_closed, start_button, emergency_stop,
             safety_door, air_pressure, scanner_ready, tower_light, buzzer, cycle_time_sec,
             result, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row)

    alarms = [
        ("STATION-2", "TESTER_UNSTABLE", "Tester value unstable", "ACTIVE", now, ""),
        ("STATION-3", "DUT_NOT_PRESENT", "DUT not present", "ACTIVE", now, ""),
        ("STATION-1", "LOW_AIR_PRESSURE", "Low air pressure warning", "CLEARED", now, now),
    ]
    for row in alarms:
        run_sql("""
            INSERT INTO alarm_log
            (station, alarm_code, alarm_message, alarm_status, created_at, cleared_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, row)

    downtime = [
        ("STATION-2", "Tester unstable", now, "", 0, "OPEN"),
        ("STATION-3", "No DUT / loading issue", now, "", 0, "OPEN"),
        ("STATION-1", "Low air pressure", now, now, 15, "CLOSED"),
    ]
    for row in downtime:
        run_sql("""
            INSERT INTO downtime_log
            (station, reason, start_time, end_time, duration_min, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, row)

    test_rows = [
        ("STATION-1", "operator01", "A", "MC-01", "FX-01", "PCB-A-LOT01-SN0001", "PCB-A", "LOT01", "SN0001", 5.01, 0.10, 12.00, "PASS", "", "No", 0, "All criteria OK", now),
        ("STATION-1", "operator01", "A", "MC-01", "FX-01", "PCB-A-LOT01-SN0002", "PCB-A", "LOT01", "SN0002", 4.70, 0.11, 12.00, "FAIL", "5V_LOW", "Yes", 0, "5V Rail too low", now),
        ("STATION-2", "operator02", "A", "MC-02", "FX-02", "PCB-B-LOT02-SN0003", "PCB-B", "LOT02", "SN0003", 5.10, 0.25, 12.00, "HOLD", "CURRENT_HIGH", "No", 0, "Need engineer review", now),
        ("STATION-2", "operator02", "A", "MC-02", "FX-02", "PCB-C-LOT03-SN0004", "PCB-C", "LOT03", "SN0004", 5.00, 0.10, 12.30, "REWORK", "CLOCK_HIGH", "Yes", 1, "Retest after repair", now),
    ]
    for row in test_rows:
        run_sql("""
            INSERT INTO test_log
            (station, operator, shift, machine_id, fixture_id, barcode, part_no, lot, serial,
             voltage, current, clock, result, defect_code, rework_flag, retest_count, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row)

    risks = [
        ("R-01", "PRJ-001", "Material Risk", "Cable material partial", "Cable process delay", "Escalate material readiness", "SCM", "Open", "Yes", "L3", "May block Cable process", "Yes", now, now),
        ("R-02", "PRJ-001", "Production Risk", "SMT build gap", "Delivery gap", "Prepare Saturday OT", "PROD", "Open", "Yes", "L3", "Main critical path", "Yes", now, now),
        ("I-01", "PRJ-001", "Issue", "Tester value unstable", "False fail risk", "Clean fixture and verify", "ENG", "Open", "No", "L1", "", "No", now, now),
        ("R-03", "PRJ-003", "Supplier Risk", "Special IC no ETA", "NPI delay", "Ask supplier and find second source", "SCM", "Open", "Yes", "L4", "Customer sample may delay", "Yes", now, now),
    ]
    for row in risks:
        run_sql("""
            INSERT INTO risk_log
            (item_no, project_code, category, description, impact, action, owner,
             status, escalation_required, escalation_level, escalation_reason, shipment_impact, opened_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row)

    changes = [
        ("CUST-01", "PRJ-001", "Customer Change", "Customer changes delivery priority", "New request", "Schedule", "Review WBS and buffer", "PM", "Reviewing", "No", now),
        ("MAT-01", "PRJ-001", "Material Change", "Cable material ETA changed", "Supplier delay", "Cable process", "Confirm new ETA", "SCM", "Open", "Yes", now),
        ("SUP-01", "PRJ-002", "Supplier Control Change", "Terminal supplier lead time changed", "Supplier update", "Material readiness", "Escalate supplier follow-up", "SCM", "Open", "Yes", now),
        ("PROC-01", "PRJ-001", "Process Change", "Use backup tester", "Tester unstable", "Function test", "Validate backup tester before use", "ENG", "Reviewing", "Yes", now),
    ]
    for row in changes:
        run_sql("""
            INSERT INTO control_change
            (change_no, project_code, change_type, description, reason, impact_area,
             action, owner, approval_status, escalation_required, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, row)


# -----------------------------
# UI helper
# -----------------------------

def thai_note(text):
    """Show Thai helper text."""
    st.markdown(f'<div class="thai-note">{text}</div>', unsafe_allow_html=True)


def show_status_card(title, value, card_type):
    """Show colored card."""
    css_class = {
        "pass": "pass-card",
        "fail": "fail-card",
        "warn": "warn-card",
        "info": "info-card",
        "grey": "grey-card",
    }[card_type]

    st.markdown(
        f'<div class="big-card {css_class}">{title}<br>{value}</div>',
        unsafe_allow_html=True
    )


def show_signal(name, value):
    """Show ON/OFF signal."""
    css_class = "signal-on" if value else "signal-off"
    text = "ON" if value else "OFF"
    st.markdown(f'<div class="{css_class}">{name}<br>{text}</div>', unsafe_allow_html=True)


def show_tiny_pie(label_counts, title):
    """Show tiny pie chart."""
    if len(label_counts) == 0:
        st.info("No data")
        return

    fig, ax = plt.subplots(figsize=(1.2, 1.05))
    ax.pie(label_counts.values, labels=label_counts.index, autopct="%1.0f%%", textprops={"fontsize": 4.5})
    ax.set_title(title, fontsize=6)
    st.pyplot(fig, use_container_width=False)


def add_audit(area, item_ref, action, changed_by):
    """Add audit log."""
    run_sql("""
        INSERT INTO audit_log
        (area, item_ref, action, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?)
    """, (area, item_ref, action, changed_by, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


# -----------------------------
# Logic functions
# -----------------------------

def classify_wbs_status(gap_qty, capacity_qty, critical_flag, dependency):
    """Classify WBS issue type."""
    if gap_qty <= 0:
        return "OK"

    if "receive" in dependency.lower() or "eta" in dependency.lower() or "ready" in dependency.lower():
        return "Waiting Upstream"

    if gap_qty > capacity_qty:
        return "Bottleneck"

    if critical_flag == "Yes":
        return "Critical Path"

    return "Schedule Gap"


def read_fake_machine_signals(mode):
    """Simulate machine input signals by mode."""
    signals = {
        "dut_present": 1,
        "clamp_closed": 1,
        "start_button": 1,
        "emergency_stop": 0,
        "safety_door": 1,
        "air_pressure": 1,
        "scanner_ready": 1,
    }

    if mode == "No DUT":
        signals["dut_present"] = 0
    elif mode == "Emergency Stop":
        signals["emergency_stop"] = 1
    elif mode == "Low Air Pressure":
        signals["air_pressure"] = 0
    elif mode == "Scanner Disconnected":
        signals["scanner_ready"] = 0
    elif mode == "Safety Door Open":
        signals["safety_door"] = 0

    return signals


def run_machine_cycle(station, mode):
    """Simulate one machine cycle."""
    signals = read_fake_machine_signals(mode)
    cycle_time = round(random.uniform(7.5, 14.0), 2)

    if signals["emergency_stop"] == 1:
        state, result, tower, buzzer, msg, alarm = "ERROR", "ERROR", "RED", 1, "Emergency stop active", "EMERGENCY_STOP"
    elif signals["dut_present"] == 0:
        state, result, tower, buzzer, msg, alarm = "ERROR", "ERROR", "YELLOW", 1, "DUT not present", "DUT_NOT_PRESENT"
    elif signals["air_pressure"] == 0:
        state, result, tower, buzzer, msg, alarm = "ERROR", "ERROR", "YELLOW", 1, "Low air pressure", "LOW_AIR_PRESSURE"
    elif signals["scanner_ready"] == 0:
        state, result, tower, buzzer, msg, alarm = "ERROR", "ERROR", "YELLOW", 1, "Scanner disconnected", "SCANNER_DISCONNECTED"
    elif signals["safety_door"] == 0:
        state, result, tower, buzzer, msg, alarm = "ERROR", "ERROR", "RED", 1, "Safety door open", "SAFETY_DOOR_OPEN"
    else:
        fail = mode == "Tester Unstable" or random.choice([False, False, False, True])
        if fail:
            state, result, tower, buzzer, msg, alarm = "FAIL", "FAIL", "RED", 1, "Tester fail", "TEST_FAIL"
        else:
            state, result, tower, buzzer, msg, alarm = "PASS", "PASS", "GREEN", 0, "Cycle complete", ""

    return {
        "station": station,
        "station_state": state,
        "dut_present": signals["dut_present"],
        "clamp_closed": signals["clamp_closed"],
        "start_button": signals["start_button"],
        "emergency_stop": signals["emergency_stop"],
        "safety_door": signals["safety_door"],
        "air_pressure": signals["air_pressure"],
        "scanner_ready": signals["scanner_ready"],
        "tower_light": tower,
        "buzzer": buzzer,
        "cycle_time_sec": cycle_time,
        "result": result,
        "message": msg,
        "alarm_code": alarm,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def save_station_event(event):
    """Save machine event and alarm."""
    run_sql("""
        INSERT INTO station_event
        (station, station_state, dut_present, clamp_closed, start_button, emergency_stop,
         safety_door, air_pressure, scanner_ready, tower_light, buzzer, cycle_time_sec,
         result, message, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        event["station"], event["station_state"], event["dut_present"], event["clamp_closed"],
        event["start_button"], event["emergency_stop"], event["safety_door"], event["air_pressure"],
        event["scanner_ready"], event["tower_light"], event["buzzer"], event["cycle_time_sec"],
        event["result"], event["message"], event["created_at"]
    ))

    if event["alarm_code"] != "":
        run_sql("""
            INSERT INTO alarm_log
            (station, alarm_code, alarm_message, alarm_status, created_at, cleared_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (event["station"], event["alarm_code"], event["message"], "ACTIVE", event["created_at"], ""))

        run_sql("""
            INSERT INTO downtime_log
            (station, reason, start_time, end_time, duration_min, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (event["station"], event["message"], event["created_at"], "", 0, "OPEN"))


def parse_barcode(barcode):
    """Split barcode into part, lot, serial."""
    text = barcode.strip().upper()
    if text == "":
        return False, "", "", "", "Barcode is empty"

    parts = text.split("-")
    if len(parts) != 4:
        return False, "", "", "", "Barcode format must be PCB-X-LOT-SERIAL"

    part_no = parts[0] + "-" + parts[1]
    lot = parts[2]
    serial = parts[3]

    if part_no not in ["PCB-A", "PCB-B", "PCB-C"]:
        return False, "", "", "", "Unknown part"
    if not lot.startswith("LOT"):
        return False, "", "", "", "Lot must start with LOT"
    if not serial.startswith("SN"):
        return False, "", "", "", "Serial must start with SN"

    return True, part_no, lot, serial, "Barcode OK"


def read_fake_tester(mode):
    """Simulate PCB tester values by mode."""
    if mode == "Force PASS":
        return 5.00, 0.10, 12.00
    if mode == "Force 5V FAIL":
        return 4.70, 0.10, 12.00
    if mode == "Force Current FAIL":
        return 5.00, 0.25, 12.00
    if mode == "Force Clock FAIL":
        return 5.00, 0.10, 12.30
    return round(random.uniform(4.70, 5.30), 2), round(random.uniform(0.04, 0.22), 2), round(random.uniform(11.80, 12.30), 2)


def judge_pcb_result(voltage, current, clock, quality_mode):
    """Check PCB functional test criteria."""
    if quality_mode == "HOLD":
        return "HOLD", "ENGINEER_REVIEW", "Need engineer review"

    result = "PASS"
    defects = []
    messages = []

    if voltage < 4.80:
        result = "FAIL"; defects.append("5V_LOW"); messages.append("5V Rail too low")
    if voltage > 5.20:
        result = "FAIL"; defects.append("5V_HIGH"); messages.append("5V Rail too high")
    if current < 0.05:
        result = "FAIL"; defects.append("CURRENT_LOW"); messages.append("Current too low")
    if current > 0.20:
        result = "FAIL"; defects.append("CURRENT_HIGH"); messages.append("Current too high")
    if clock < 11.90:
        result = "FAIL"; defects.append("CLOCK_LOW"); messages.append("Clock too low")
    if clock > 12.10:
        result = "FAIL"; defects.append("CLOCK_HIGH"); messages.append("Clock too high")

    if quality_mode == "REWORK" and result == "FAIL":
        return "REWORK", ",".join(defects), "Repair needed"

    if result == "PASS":
        return "PASS", "", "All criteria OK"

    return "FAIL", ",".join(defects), "; ".join(messages)


def save_test(data):
    """Save test result."""
    try:
        run_sql("""
            INSERT INTO test_log
            (station, operator, shift, machine_id, fixture_id, barcode, part_no, lot, serial,
             voltage, current, clock, result, defect_code, rework_flag, retest_count, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["station"], data["operator"], data["shift"], data["machine_id"], data["fixture_id"],
            data["barcode"], data["part_no"], data["lot"], data["serial"],
            data["voltage"], data["current"], data["clock"], data["result"], data["defect_code"],
            data["rework_flag"], data["retest_count"], data["message"], data["created_at"]
        ))
        return True, "Saved"
    except sqlite3.IntegrityError:
        return False, "Duplicate serial"


# -----------------------------
# Pages
# -----------------------------

def page_today_control():
    st.title("00 - Today Factory Control")
    thai_note("หน้านี้ตอบคำถามหลัก: วันนี้ไลน์รันได้ไหม มี alarm, material risk, bottleneck หรือ escalation ไหม")

    events = read_sql("SELECT * FROM station_event ORDER BY id DESC")
    alarms = read_sql("SELECT * FROM alarm_log ORDER BY id DESC")
    tests = read_sql("SELECT * FROM test_log ORDER BY id DESC")
    materials = read_sql("SELECT * FROM materials")
    wbs = read_sql("SELECT * FROM wbs_weekly")
    risks = read_sql("SELECT * FROM risk_log")
    changes = read_sql("SELECT * FROM control_change")

    active_alarm = len(alarms[alarms["alarm_status"] == "ACTIVE"])
    material_risk = len(materials[materials["status"] == "Risk"])
    escalation = len(risks[risks["escalation_required"] == "Yes"]) + len(changes[changes["escalation_required"] == "Yes"])

    last_state = events.iloc[0]["station_state"] if len(events) > 0 else "IDLE"
    avg_cycle = events["cycle_time_sec"].mean() if len(events) > 0 else 0

    yield_percent = 0
    if len(tests) > 0:
        yield_percent = len(tests[tests["result"] == "PASS"]) / len(tests) * 100

    wbs["gap_qty"] = wbs["plan_qty"] - wbs["actual_qty"]
    wbs["issue_type"] = wbs.apply(lambda r: classify_wbs_status(r["gap_qty"], r["capacity_qty"], r["critical_flag"], r["dependency"]), axis=1)
    bottleneck = len(wbs[wbs["issue_type"] == "Bottleneck"])

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: show_status_card("STATE", last_state, "pass" if last_state == "PASS" else "fail" if last_state in ["FAIL","ERROR"] else "info")
    with c2: show_status_card("ALARM", active_alarm, "fail" if active_alarm else "pass")
    with c3: show_status_card("MAT RISK", material_risk, "fail" if material_risk else "pass")
    with c4: show_status_card("BOTTLENECK", bottleneck, "fail" if bottleneck else "pass")
    with c5: show_status_card("ESCALATE", escalation, "fail" if escalation else "pass")
    with c6: show_status_card("YIELD", f"{yield_percent:.1f}%", "pass" if yield_percent >= 90 else "warn")

    st.subheader("Critical Watch List")
    watch = wbs[wbs["issue_type"].isin(["Bottleneck", "Waiting Upstream", "Critical Path"])]
    st.dataframe(watch[["scenario_name","process_name","sub_work","dependency","week_no","gap_qty","issue_type","risk_note"]], use_container_width=True, height=260)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Active Alarm")
        st.dataframe(alarms[alarms["alarm_status"] == "ACTIVE"], use_container_width=True, height=180)
    with col2:
        st.subheader("Escalation")
        st.dataframe(risks[risks["escalation_required"] == "Yes"][["item_no","category","description","escalation_level","shipment_impact"]], use_container_width=True, height=180)


def page_project_program():
    st.title("01 - Project / Program Control")
    thai_note("หมวดนี้คือการวางแผนและปรับแผน: RFQ/NPI, material, WBS, recovery plan, scenario compare")

    tab_project, tab_material, tab_wbs, tab_recovery, tab_compare = st.tabs([
        "RFQ / NPI", "Material Readiness", "WBS View", "Revise / Create Plan", "Scenario Compare"
    ])

    with tab_project:
        st.dataframe(read_sql("SELECT * FROM projects"), use_container_width=True, height=220)

    with tab_material:
        df = read_sql("SELECT * FROM materials")
        df["received_percent"] = (df["received_qty"] / df["required_qty"] * 100).round(1)
        st.dataframe(df, use_container_width=True, height=260)

        st.subheader("Simulate Material Delay")
        material_list = df["material_name"].tolist()
        selected_material = st.selectbox("Material", material_list)
        if st.button("Delay Material"):
            run_sql("UPDATE materials SET status = ? WHERE material_name = ?", ("Risk", selected_material))
            add_audit("MATERIAL", selected_material, "Set material to Risk", "PM")
            st.warning("Material set to Risk. Please check WBS impact process.")

    with tab_wbs:
        df = read_sql("SELECT * FROM wbs_weekly")
        project = st.selectbox("Project", df["project_code"].unique().tolist(), key="wbs_view_project")
        scenario = st.selectbox("Scenario", df[df["project_code"] == project]["scenario_name"].unique().tolist(), key="wbs_view_scenario")
        p_df = df[(df["project_code"] == project) & (df["scenario_name"] == scenario)].copy()
        p_df["gap_qty"] = p_df["plan_qty"] - p_df["actual_qty"]
        p_df["issue_type"] = p_df.apply(lambda r: classify_wbs_status(r["gap_qty"], r["capacity_qty"], r["critical_flag"], r["dependency"]), axis=1)

        c1, c2, c3, c4 = st.columns(4)
        with c1: show_status_card("PLAN", int(p_df["plan_qty"].sum()), "info")
        with c2: show_status_card("ACTUAL", int(p_df["actual_qty"].sum()), "pass")
        with c3: show_status_card("GAP", int(p_df["gap_qty"].sum()), "warn")
        with c4: show_status_card("BOTTLENECK", len(p_df[p_df["issue_type"] == "Bottleneck"]), "fail")

        st.dataframe(p_df[["scenario_name","process_name","sub_work","dependency","week_no","plan_qty","actual_qty","gap_qty","capacity_qty","issue_type","risk_note","status"]], use_container_width=True, height=330)

    with tab_recovery:
        st.subheader("Update Actual / Revise Plan / Add New WBS")
        df = read_sql("SELECT * FROM wbs_weekly")
        row_label = df.apply(lambda r: f'{r["id"]} | {r["scenario_name"]} | {r["process_name"]} | W{r["week_no"]} | {r["sub_work"]}', axis=1).tolist()
        selected_label = st.selectbox("Select WBS Row", row_label)
        selected_id = int(selected_label.split("|")[0].strip())
        selected = df[df["id"] == selected_id].iloc[0]

        new_plan = st.number_input("Plan Qty", min_value=0, value=int(selected["plan_qty"]))
        new_actual = st.number_input("Actual Qty", min_value=0, value=int(selected["actual_qty"]))
        new_capacity = st.number_input("Capacity Qty", min_value=1, value=int(selected["capacity_qty"]))
        new_status = st.selectbox("Status", ["Open", "Gap", "Done"], index=["Open","Gap","Done"].index(selected["status"]))
        new_risk = st.text_input("Risk Note", selected["risk_note"])
        changed_by = st.text_input("Changed By", "PM")

        if st.button("Update Selected WBS Row"):
            run_sql("""
                UPDATE wbs_weekly
                SET plan_qty = ?, actual_qty = ?, capacity_qty = ?, status = ?, risk_note = ?
                WHERE id = ?
            """, (new_plan, new_actual, new_capacity, new_status, new_risk, selected_id))
            add_audit("WBS", str(selected_id), "Update WBS row", changed_by)
            st.success("WBS row updated")

        st.subheader("Add New WBS Row")
        project_code = st.text_input("Project Code", "PRJ-001")
        scenario_name = st.selectbox("Scenario Name", ["Base Plan", "Recovery Plan", "Saturday OT Plan", "Extra Shift Plan"])
        process_name = st.selectbox("Process", ["Injection", "Cable", "SMT", "Final Inspection", "Packing", "Rework"])
        sub_work = st.text_input("Sub Work", "New sub work")
        dependency = st.text_input("Dependency", "Previous process")
        week_no = st.number_input("Week No", min_value=1, value=1)
        plan_qty = st.number_input("New Plan Qty", min_value=0, value=100)
        actual_qty = st.number_input("New Actual Qty", min_value=0, value=0)
        capacity_qty = st.number_input("New Capacity Qty", min_value=1, value=100)
        critical_flag = st.selectbox("Critical Flag", ["No", "Yes"])
        risk_note = st.text_input("New Risk Note", "Need monitor")
        status = st.selectbox("New Status", ["Open", "Gap", "Done"])

        if st.button("Add WBS Row"):
            run_sql("""
                INSERT INTO wbs_weekly
                (project_code, scenario_name, process_name, sub_work, dependency, week_no,
                 plan_qty, actual_qty, capacity_qty, critical_flag, risk_note, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (project_code, scenario_name, process_name, sub_work, dependency, week_no, plan_qty, actual_qty, capacity_qty, critical_flag, risk_note, status))
            add_audit("WBS", project_code, f"Add WBS row {scenario_name}", changed_by)
            st.success("New WBS row added")

    with tab_compare:
        df = read_sql("SELECT * FROM wbs_weekly")
        project = st.selectbox("Project", df["project_code"].unique().tolist(), key="compare_project")
        summary = df[df["project_code"] == project].copy()
        summary["gap_qty"] = summary["plan_qty"] - summary["actual_qty"]
        compare = summary.groupby("scenario_name")[["plan_qty","actual_qty","gap_qty","capacity_qty"]].sum().reset_index()
        st.dataframe(compare, use_container_width=True, height=180)
        st.bar_chart(compare.set_index("scenario_name")[["plan_qty","actual_qty","gap_qty"]], height=260)


def page_automation_machine():
    st.title("02 - Automation / Machine Control")
    thai_note("หมวดนี้จำลองเครื่องจักร/fixture/tester: input signal, output signal, station state, cycle time, downtime, alarm")

    station = st.selectbox("Station", ["STATION-1", "STATION-2", "STATION-3"])
    mode = st.selectbox("Machine Mode", ["Normal", "Tester Unstable", "No DUT", "Emergency Stop", "Low Air Pressure", "Scanner Disconnected", "Safety Door Open"])
    run_cycle = st.button("RUN MACHINE CYCLE", use_container_width=True)

    if run_cycle:
        event = run_machine_cycle(station, mode)
        save_station_event(event)

        card_type = "pass" if event["station_state"] == "PASS" else "fail"
        show_status_card(f'MACHINE {event["station_state"]}', event["message"], card_type)

        st.subheader("Input Signals")
        s1, s2, s3, s4, s5, s6, s7 = st.columns(7)
        with s1: show_signal("DUT", event["dut_present"])
        with s2: show_signal("CLAMP", event["clamp_closed"])
        with s3: show_signal("START", event["start_button"])
        with s4: show_signal("E-STOP", event["emergency_stop"])
        with s5: show_signal("DOOR", event["safety_door"])
        with s6: show_signal("AIR", event["air_pressure"])
        with s7: show_signal("SCANNER", event["scanner_ready"])

        st.subheader("Output Signals")
        o1, o2, o3 = st.columns(3)
        with o1: show_status_card("TOWER", event["tower_light"], "pass" if event["tower_light"] == "GREEN" else "fail" if event["tower_light"] == "RED" else "warn")
        with o2: show_signal("BUZZER", event["buzzer"])
        with o3: show_status_card("CYCLE", f'{event["cycle_time_sec"]} sec', "info")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Alarm Log")
        alarms = read_sql("SELECT * FROM alarm_log ORDER BY id DESC")
        st.dataframe(alarms, use_container_width=True, height=240)
        active = alarms[alarms["alarm_status"] == "ACTIVE"] if len(alarms) > 0 else pd.DataFrame()
        if len(active) > 0:
            alarm_id = st.selectbox("Clear Alarm ID", active["id"].tolist())
            if st.button("CLEAR ALARM"):
                run_sql("UPDATE alarm_log SET alarm_status = ?, cleared_at = ? WHERE id = ?", ("CLEARED", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), int(alarm_id)))
                add_audit("ALARM", str(alarm_id), "Clear alarm", "operator")
                st.success("Alarm cleared")
    with col2:
        st.subheader("Downtime Log")
        st.dataframe(read_sql("SELECT * FROM downtime_log ORDER BY id DESC"), use_container_width=True, height=240)


def page_traceability_quality():
    st.title("03 - Traceability / Quality Control")
    thai_note("หมวดนี้คือ station หน้าไลน์: scan barcode, กัน serial ซ้ำ, อ่านค่า tester, PASS/FAIL, REWORK, HOLD")

    tab_station, tab_dashboard, tab_history = st.tabs(["Station", "Dashboard", "History"])

    with tab_station:
        left, right = st.columns([1, 1])
        with left:
            station = st.selectbox("Station", ["STATION-1","STATION-2","STATION-3"], key="trace_station")
            operator = st.text_input("Operator", "operator01")
            shift = st.selectbox("Shift", ["A", "B", "C"])
            machine_id = st.text_input("Machine ID", "MC-01")
            fixture_id = st.text_input("Fixture ID", "FX-01")
            barcode = st.text_input("Scan barcode here", value="PCB-A-LOT01-SN0005")
            tester_mode = st.selectbox("Tester Mode", ["Random", "Force PASS", "Force 5V FAIL", "Force Current FAIL", "Force Clock FAIL"])
            quality_mode = st.selectbox("Quality Mode", ["NORMAL", "REWORK", "HOLD"])
            run_button = st.button("RUN TEST", use_container_width=True)

        with right:
            st.subheader("Current Result")
            if run_button:
                ok, part_no, lot, serial, msg = parse_barcode(barcode)
                if not ok:
                    show_status_card("BARCODE ERROR", msg, "fail")
                else:
                    voltage, current, clock = read_fake_tester(tester_mode)
                    result, defect_code, message = judge_pcb_result(voltage, current, clock, quality_mode)
                    data = {
                        "station": station, "operator": operator, "shift": shift, "machine_id": machine_id, "fixture_id": fixture_id,
                        "barcode": barcode.strip().upper(), "part_no": part_no, "lot": lot, "serial": serial,
                        "voltage": voltage, "current": current, "clock": clock, "result": result, "defect_code": defect_code,
                        "rework_flag": "Yes" if result == "REWORK" else "No",
                        "retest_count": 1 if result == "REWORK" else 0,
                        "message": message, "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    saved, save_msg = save_test(data)
                    if saved:
                        show_status_card(result, serial if result == "PASS" else defect_code, "pass" if result == "PASS" else "warn" if result in ["REWORK","HOLD"] else "fail")
                        st.write(f"5V Rail: `{voltage} V`")
                        st.write(f"Current: `{current} A`")
                        st.write(f"Clock: `{clock} MHz`")
                        st.write(message)
                    else:
                        show_status_card("SAVE ERROR", save_msg, "fail")

    with tab_dashboard:
        df = read_sql("SELECT * FROM test_log ORDER BY id DESC")
        if len(df) == 0:
            st.info("No data yet.")
        else:
            c1, c2, c3, c4 = st.columns(4)
            with c1: show_status_card("TOTAL", len(df), "info")
            with c2: show_status_card("PASS", len(df[df["result"]=="PASS"]), "pass")
            with c3: show_status_card("FAIL", len(df[df["result"]=="FAIL"]), "fail")
            with c4: show_status_card("HOLD/REWORK", len(df[df["result"].isin(["HOLD","REWORK"])]), "warn")
            st.dataframe(df[["created_at","station","machine_id","fixture_id","serial","result","defect_code","rework_flag","retest_count"]].head(20), use_container_width=True, height=300)

    with tab_history:
        df = read_sql("SELECT * FROM test_log ORDER BY id DESC")
        st.dataframe(df, use_container_width=True, height=430)
        if len(df) > 0:
            st.download_button("Export CSV", df.to_csv(index=False).encode("utf-8"), "test_log.csv", "text/csv")


def validate_label(part_no, lot, serial, qr_status):
    """Check label text."""
    if part_no.strip().upper() not in ["PCB-A","PCB-B","PCB-C"]:
        return "FAIL", "Unknown part"
    if not lot.strip().upper().startswith("LOT"):
        return "FAIL", "Lot format error"
    if not serial.strip().upper().startswith("SN"):
        return "FAIL", "Serial format error"
    if qr_status == "MISSING":
        return "FAIL", "QR missing"
    existing = read_sql("SELECT * FROM test_log WHERE serial = ?", (serial.strip().upper(),))
    if len(existing) > 0:
        return "FAIL", "Duplicate serial in traceability"
    return "PASS", "Label OK"


def page_camera_ocr():
    st.title("04 - Camera / OCR / Vision")
    thai_note("หมวดนี้จำลองกล้องช่วยตรวจ label: ภาพจากกล้อง -> OCR อ่านข้อความ -> ตรวจ lot/serial/QR/duplicate")

    st.warning("Demo only: sample image and fake OCR text. Real camera / OCR / printer can be added later.")

    ocr_df = pd.read_csv("data/fake_camera_ocr.csv")
    image_names = ocr_df["image_name"].tolist()
    left, right = st.columns([1.2, 1])

    with left:
        st.subheader("Camera Side")
        selected_image = st.selectbox("Captured Image", image_names)
        image = Image.open(IMAGE_FOLDER / selected_image)
        st.image(image, caption="Image from camera simulation", use_container_width=True)

    with right:
        st.subheader("OCR / Validation Side")
        row = ocr_df[ocr_df["image_name"] == selected_image].iloc[0]
        st.caption(f"Case: {row['case_name']}")
        part_no = st.text_input("OCR Part No", row["part_no"])
        lot = st.text_input("OCR Lot", row["lot"])
        serial = st.text_input("OCR Serial", row["serial"])
        qr_status = st.selectbox("QR Status", ["OK", "MISSING"], index=["OK","MISSING"].index(row["qr_status"]))

        if st.button("Check OCR Text", use_container_width=True):
            result, message = validate_label(part_no, lot, serial, qr_status)
            show_status_card(f"LABEL {result}", message, "pass" if result == "PASS" else "fail")


def page_risk_change():
    st.title("05 - Risk / Escalation / Control Change")
    thai_note("หมวดนี้เก็บ risk, issue, escalation, customer/material/supplier/process change และ audit log")

    tab_risk, tab_change, tab_audit = st.tabs(["Risk / Escalation", "Control Change", "Audit Log"])

    with tab_risk:
        df = read_sql("SELECT * FROM risk_log ORDER BY id DESC")
        c1,c2,c3,c4 = st.columns(4)
        with c1: show_status_card("OPEN", len(df[df["status"]=="Open"]), "fail")
        with c2: show_status_card("ESCALATE", len(df[df["escalation_required"]=="Yes"]), "fail")
        with c3: show_status_card("SHIP IMPACT", len(df[df["shipment_impact"]=="Yes"]), "warn")
        with c4: show_status_card("CLOSED", len(df[df["status"]=="Closed"]), "pass")
        st.dataframe(df, use_container_width=True, height=260)

        item_no = st.selectbox("Risk Item", df["item_no"].tolist())
        current = df[df["item_no"] == item_no].iloc[0]
        new_status = st.selectbox("Risk Status", ["Open","Mitigated","Closed"], index=["Open","Mitigated","Closed"].index(current["status"]))
        escalation_required = st.selectbox("Escalation Required?", ["No","Yes"], index=["No","Yes"].index(current["escalation_required"]))
        escalation_level = st.selectbox("Escalation Level", ["L1","L2","L3","L4"], index=["L1","L2","L3","L4"].index(current["escalation_level"]))
        shipment_impact = st.selectbox("Shipment Impact?", ["No","Yes"], index=["No","Yes"].index(current["shipment_impact"]))
        changed_by = st.text_input("Changed By", "PM", key="risk_changed_by")
        if st.button("Update Risk"):
            run_sql("""
                UPDATE risk_log
                SET status = ?, escalation_required = ?, escalation_level = ?, shipment_impact = ?, updated_at = ?
                WHERE item_no = ?
            """, (new_status, escalation_required, escalation_level, shipment_impact, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), item_no))
            add_audit("RISK", item_no, f"Update risk to {new_status}", changed_by)
            st.success("Risk updated")

    with tab_change:
        df = read_sql("SELECT * FROM control_change ORDER BY id DESC")
        st.dataframe(df, use_container_width=True, height=250)

        st.subheader("Add Control Change")
        change_no = st.text_input("Change No", "CHG-99")
        project_code = st.text_input("Project", "PRJ-001")
        change_type = st.selectbox("Change Type", ["Customer Change","Material Change","Supplier Control Change","Process Change"])
        description = st.text_input("Description", "New change")
        reason = st.text_input("Reason", "Change reason")
        impact_area = st.selectbox("Impact Area", ["Schedule","Material","Quality","Process","Delivery"])
        action = st.text_input("Action", "Review and update plan")
        owner = st.selectbox("Owner", ["PM","ENG","SCM","PROD","QA","LOG"])
        approval_status = st.selectbox("Approval Status", ["Open","Reviewing","Approved","Rejected"])
        escalation_required = st.selectbox("Escalation Required?", ["No","Yes"], key="chg_escalate")
        changed_by = st.text_input("Changed By", "PM", key="chg_changed_by")

        if st.button("Add Control Change"):
            try:
                run_sql("""
                    INSERT INTO control_change
                    (change_no, project_code, change_type, description, reason, impact_area,
                     action, owner, approval_status, escalation_required, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (change_no, project_code, change_type, description, reason, impact_area, action, owner, approval_status, escalation_required, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                add_audit("CONTROL_CHANGE", change_no, f"Add {change_type}", changed_by)
                st.success("Control change added")
            except sqlite3.IntegrityError:
                st.error("Duplicate change number")

    with tab_audit:
        st.dataframe(read_sql("SELECT * FROM audit_log ORDER BY id DESC"), use_container_width=True, height=430)


def page_reporting():
    st.title("06 - Reporting / Analytics")
    thai_note("หมวดนี้ใช้ดูข้อมูลย้อนหลังและ export CSV")

    report_type = st.selectbox("Report Type", ["Station Event","Downtime Log","Alarm Log","Test Log","WBS Weekly","Risk Log","Control Change","Audit Log"])
    table_map = {
        "Station Event": "station_event",
        "Downtime Log": "downtime_log",
        "Alarm Log": "alarm_log",
        "Test Log": "test_log",
        "WBS Weekly": "wbs_weekly",
        "Risk Log": "risk_log",
        "Control Change": "control_change",
        "Audit Log": "audit_log",
    }
    table = table_map[report_type]
    df = read_sql(f"SELECT * FROM {table} ORDER BY id DESC")
    st.dataframe(df, use_container_width=True, height=430)
    if len(df) > 0:
        st.download_button("Export CSV", df.to_csv(index=False).encode("utf-8"), f"{table}.csv", "text/csv")


# -----------------------------
# Main menu
# -----------------------------

create_tables()
seed_data()

st.sidebar.title("Factory Operation & Automation V8")

page = st.sidebar.radio(
    "Category",
    [
        "Today Factory Control",
        "Project / Program Control",
        "Automation / Machine Control",
        "Traceability / Quality Control",
        "Camera / OCR / Vision",
        "Risk / Escalation / Control Change",
        "Reporting / Analytics",
    ]
)

if page == "Today Factory Control":
    page_today_control()
elif page == "Project / Program Control":
    page_project_program()
elif page == "Automation / Machine Control":
    page_automation_machine()
elif page == "Traceability / Quality Control":
    page_traceability_quality()
elif page == "Camera / OCR / Vision":
    page_camera_ocr()
elif page == "Risk / Escalation / Control Change":
    page_risk_change()
elif page == "Reporting / Analytics":
    page_reporting()
