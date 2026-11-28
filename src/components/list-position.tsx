"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";

/**
 * จำว่าล่าสุดอยู่หน้ารายการไหน กรองอะไรไว้ และเลื่อนลงไปถึงตรงไหน
 * ปุ่ม "← กลับ" ในหน้ารายละเอียดจะพากลับไปจุดเดิมเป๊ะ ไม่ใช่หน้าแรกบนสุด
 *
 * จำแยกเป็นกลุ่ม: หลังบ้าน (admin) กับฝั่งหัวหน้า (public) จะได้ไม่ข้ามไปมา
 * เก็บไว้ในแท็บนี้เท่านั้น ปิดแท็บแล้วลืม
 */
type Area = "admin" | "public";
type Saved = { url: string; y: number };

const savedKey = (area: Area) => `list-position:${area}`;
const restoreKey = (area: Area) => `list-position-restore:${area}`;

function readSaved(area: Area): Saved | null {
  try {
    const raw = sessionStorage.getItem(savedKey(area));
    return raw ? (JSON.parse(raw) as Saved) : null;
  } catch {
    return null;
  }
}

/** วางไว้ในหน้ารายการ — คอยจำตำแหน่ง และเลื่อนกลับจุดเดิมเมื่อกลับมาจากปุ่ม "← กลับ" */
export function ListPositionKeeper({ area }: { area: Area }) {
  useEffect(() => {
    // กลับมาจากปุ่ม "← กลับ" → เลื่อนไปจุดเดิม (รอให้รายการวาดเสร็จก่อน)
    try {
      if (sessionStorage.getItem(restoreKey(area))) {
        sessionStorage.removeItem(restoreKey(area));
        const saved = readSaved(area);
        if (saved) setTimeout(() => window.scrollTo(0, saved.y), 0);
      }
    } catch {}

    // จำเฉพาะตอนยังอยู่หน้ารายการนี้ — กันจังหวะที่หน้าเปลี่ยนไปแล้วแต่ยังไม่ปิดตัว
    const listPath = window.location.pathname;
    function saveNow() {
      if (window.location.pathname !== listPath) return;
      try {
        const saved: Saved = {
          url: window.location.pathname + window.location.search,
          y: window.scrollY,
        };
        sessionStorage.setItem(savedKey(area), JSON.stringify(saved));
      } catch {}
    }

    // ตอนเลื่อนจอ จำแบบหน่วงนิดหนึ่ง ไม่ต้องจำทุกพิกเซล
    let timer: ReturnType<typeof setTimeout> | undefined;
    function save() {
      clearTimeout(timer);
      timer = setTimeout(saveNow, 100);
    }

    // ตอนคลิก (เปิดชิ้นงาน / เปลี่ยนตัวกรอง) ต้องจำทันที ก่อนหน้าจะเปลี่ยน
    function saveOnClick() {
      clearTimeout(timer);
      saveNow();
      // ตัวกรองเปลี่ยนที่อยู่หน้าเว็บหลังคลิกนิดหนึ่ง จำซ้ำอีกรอบ
      timer = setTimeout(saveNow, 100);
    }

    saveNow();
    window.addEventListener("scroll", save, { passive: true });
    window.addEventListener("click", saveOnClick, true);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("scroll", save);
      window.removeEventListener("click", saveOnClick, true);
    };
  }, [area]);

  return null;
}

/** ปุ่ม "← กลับ" ที่พากลับไปหน้ารายการจุดเดิม ถ้าไม่เคยเปิดรายการมาก่อนจะไปที่ fallbackHref */
export function BackToListLink({
  area,
  fallbackHref,
  children,
}: {
  area: Area;
  fallbackHref: string;
  children: ReactNode;
}) {
  const router = useRouter();

  return (
    <Link
      href={fallbackHref}
      onClick={(e) => {
        // อ่านจุดที่จำไว้ตอนกดเลย (ค่าจำอยู่ในเบราว์เซอร์ ตอนวาดหน้าครั้งแรกยังไม่รู้)
        const saved = readSaved(area);
        if (!saved) return;
        e.preventDefault();
        try {
          sessionStorage.setItem(restoreKey(area), "1");
        } catch {}
        router.push(saved.url, { scroll: false });
      }}
      className="w-fit text-body-sm font-medium text-on-surface-variant hover:text-primary"
    >
      {children}
    </Link>
  );
}
