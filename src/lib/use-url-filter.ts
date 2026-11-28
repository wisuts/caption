"use client";

import { useSearchParams } from "next/navigation";

/**
 * เก็บค่าตัวกรอง (แบรนด์ / ช่องทาง / สถานะ / เรียงลำดับ) ไว้ในที่อยู่หน้าเว็บ เช่น ?brand=...
 * กดเข้าไปดูชิ้นงานแล้วกดย้อนกลับ ตัวกรองจะยังอยู่เหมือนเดิม ไม่เด้งกลับไปค่าเริ่มต้น
 *
 * เปลี่ยนที่อยู่ด้วย history.replaceState ตรง ๆ (Next.js รองรับ) จะได้ไม่ต้องโหลดข้อมูล
 * จากฐานข้อมูลใหม่ทุกครั้งที่เปลี่ยนตัวกรอง และไม่เพิ่มประวัติให้ต้องกดย้อนหลายที
 */
export function useUrlFilter<T extends string>(
  key: string,
  allowed: readonly T[],
  fallback: T
): [T, (value: T) => void] {
  const params = useSearchParams();
  const raw = params.get(key);
  const value = raw && (allowed as readonly string[]).includes(raw) ? (raw as T) : fallback;

  function setValue(next: T) {
    const url = new URL(window.location.href);
    if (next === fallback) url.searchParams.delete(key);
    else url.searchParams.set(key, next);
    window.history.replaceState(null, "", url.pathname + url.search);
  }

  return [value, setValue];
}
