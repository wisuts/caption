"use client";

import Link from "next/link";
import { useMemo, useState, type ReactNode } from "react";
import { useUrlFilter } from "@/lib/use-url-filter";
import { ListPositionKeeper } from "@/components/list-position";
import { CaptionRow } from "@/components/caption-row";
import { EmptyState } from "@/components/empty-state";
import { SortSelect } from "@/components/sort-select";
import { MarkPublishedButton } from "@/components/mark-published-button";
import { BulkPublishBar } from "@/components/bulk-publish-bar";
import { CopyLinkButton } from "@/components/copy-link-button";
import { AutoRefresh } from "@/components/auto-refresh";
import { sortCaptions, SORT_ORDERS } from "@/lib/sort-captions";
import { Button, buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { signOutAction } from "@/lib/actions/auth";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  BRANDS,
  CHANNELS,
  CAPTION_STATUSES,
  STATUS_LABEL_TH,
  type Brand,
  type Channel,
  type CaptionStatus,
  type Caption,
} from "@/lib/types";

const ALL = "all" as const;

// หน้ารวมงานของเจ้าของ (PRD 5.1) — ทุกสถานะในรายการเดียว เรียงตามความเคลื่อนไหวล่าสุด
// รับข้อมูลจริงจาก server component แม่ (src/app/admin/page.tsx) แล้วกรองฝั่ง client
export function AdminDashboardClient({ allCaptions }: { allCaptions: Caption[] }) {
  // ตัวกรองเก็บไว้ในที่อยู่หน้าเว็บ กดย้อนกลับมาแล้วยังกรองไว้เหมือนเดิม
  const [status, setStatus] = useUrlFilter<CaptionStatus | typeof ALL>(
    "status",
    [ALL, ...CAPTION_STATUSES],
    ALL
  );
  const [brand, setBrand] = useUrlFilter<Brand | typeof ALL>("brand", [ALL, ...BRANDS], ALL);
  const [channel, setChannel] = useUrlFilter<Channel | typeof ALL>(
    "channel",
    [ALL, ...CHANNELS],
    ALL
  );
  const [sort, setSort] = useUrlFilter("sort", SORT_ORDERS, "newest");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  function toggleSelected(id: string) {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  }

  const counts = useMemo(() => {
    const base: Record<CaptionStatus, number> = {
      draft: 0,
      pending_review: 0,
      changes_requested: 0,
      approved: 0,
      published: 0,
    };
    for (const c of allCaptions) base[c.status] += 1;
    return base;
  }, [allCaptions]);

  const items = useMemo(() => {
    const filtered = allCaptions.filter((c) => {
      // ชิ้นที่ "ลงแล้ว" มีเยอะและจบงานแล้ว ซ่อนไว้ก่อนให้หน้าเบา
      // จะเห็นก็ต่อเมื่อกดการ์ด "ลงแล้ว"
      const matchStatus =
        status === ALL ? c.status !== "published" : c.status === status;
      const matchBrand = brand === ALL || c.brands.includes(brand);
      const matchChannel = channel === ALL || c.channel === channel;
      return matchStatus && matchBrand && matchChannel;
    });
    return sortCaptions(filtered, sort);
  }, [allCaptions, status, brand, channel, sort]);

  // ติ๊กได้เฉพาะชิ้นที่ "ผ่าน" และต้องยังอยู่ในรายการที่กรองไว้ตอนนี้ด้วย
  // เผื่อเปลี่ยนตัวกรองหรือสถานะเปลี่ยนไปแล้วหลังติ๊กไว้
  const selectable = useMemo(
    () => items.filter((c) => c.status === "approved").map((c) => c.id),
    [items]
  );
  const selected = useMemo(
    () => selectable.filter((id) => selectedIds.includes(id)),
    [selectable, selectedIds]
  );
  const allSelected = selectable.length > 0 && selected.length === selectable.length;

  function toggleSelectAll() {
    setSelectedIds(allSelected ? [] : selectable);
  }

  return (
    <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-space-lg px-gutter-desktop py-space-xl">
      <ListPositionKeeper area="admin" />
      <div className="flex flex-col gap-space-md sm:flex-row sm:items-end sm:justify-between">
        <div className="flex flex-col gap-space-xs">
          <h1 className="text-display-lg text-on-background">จัดการแคปชันทั้งหมด</h1>
          <p className="text-body-md text-on-surface-variant">
            ดูสถานะ เพิ่ม แก้ไข และส่งแคปชันให้หัวหน้าตรวจ
          </p>
          <AutoRefresh />
        </div>
        <div className="flex items-center gap-space-sm">
          <Link href="/admin/new" className={buttonVariants({ variant: "default" })}>
            + เพิ่มแคปชันใหม่
          </Link>
          <form action={signOutAction}>
            <Button type="submit" variant="ghost">
              ออกจากระบบ
            </Button>
          </form>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-space-sm sm:grid-cols-5">
        {CAPTION_STATUSES.map((s) => (
          <button
            key={s}
            type="button"
            onClick={() => setStatus(status === s ? ALL : s)}
            className={cn(
              "flex flex-col gap-space-xs rounded-xl bg-surface-container-lowest p-space-md text-left shadow-sm transition-colors hover:bg-surface-container-low",
              status === s && "ring-2 ring-primary",
              s === "changes_requested" &&
                "bg-error-container text-on-error-container hover:bg-error-container/80"
            )}
          >
            <span className="text-label-md font-medium">{STATUS_LABEL_TH[s]}</span>
            <span className="text-display-lg leading-none">{counts[s]}</span>
          </button>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-space-md rounded-xl bg-surface-container-lowest p-space-md shadow-sm">
        <FilterField label="แบรนด์">
          <Select value={brand} onValueChange={(v) => setBrand(v as Brand | typeof ALL)}>
            <SelectTrigger>
              <SelectValue>
                {(v: Brand | typeof ALL) => (v === ALL ? "ทุกแบรนด์" : v)}
              </SelectValue>
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>ทุกแบรนด์</SelectItem>
              {BRANDS.map((b) => (
                <SelectItem key={b} value={b}>
                  {b}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </FilterField>

        <FilterField label="ช่องทาง">
          <Select
            value={channel}
            onValueChange={(v) => setChannel(v as Channel | typeof ALL)}
          >
            <SelectTrigger>
              <SelectValue>
                {(v: Channel | typeof ALL) => (v === ALL ? "ทุกช่องทาง" : v)}
              </SelectValue>
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>ทุกช่องทาง</SelectItem>
              {CHANNELS.map((c) => (
                <SelectItem key={c} value={c}>
                  {c}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </FilterField>

        <FilterField label="เรียงลำดับ">
          <SortSelect value={sort} onChange={setSort} />
        </FilterField>

        {status !== ALL && (
          <button
            type="button"
            onClick={() => setStatus(ALL)}
            className="text-label-md font-medium text-primary hover:underline"
          >
            ล้างตัวกรองสถานะ ({STATUS_LABEL_TH[status]}) ✕
          </button>
        )}
      </div>

      {allCaptions.length === 0 ? (
        <EmptyState
          title="ยังไม่มีแคปชัน กดปุ่มเพิ่มแคปชันใหม่เพื่อเริ่ม"
          action={
            <Link href="/admin/new" className={buttonVariants({ variant: "default" })}>
              + เพิ่มแคปชันใหม่
            </Link>
          }
        />
      ) : items.length === 0 ? (
        <>
          <EmptyState title="ไม่เจองานที่ตรงกับตัวกรองนี้" />
          {status === ALL && counts.published > 0 && (
            <ShowPublishedButton
              count={counts.published}
              onClick={() => setStatus("published")}
            />
          )}
        </>
      ) : (
        <>
          {/* วาง "เลือกทั้งหมด" ไว้เหนือแถบสรุปเสมอ ไม่งั้นพอแถบโผล่ขึ้นมา
              ปุ่มนี้จะถูกดันลงไปใต้เมาส์ที่เพิ่งคลิก */}
          {selectable.length > 0 && (
            <label className="flex w-fit cursor-pointer items-center gap-space-xs text-label-md text-on-surface-variant">
              <input
                type="checkbox"
                checked={allSelected}
                onChange={toggleSelectAll}
                ref={(el) => {
                  // ติ๊กบางส่วนให้ขึ้นเป็นขีดกลาง ไม่ใช่ติ๊กถูกเต็ม
                  if (el) el.indeterminate = selected.length > 0 && !allSelected;
                }}
                className="size-4 accent-primary"
              />
              {allSelected
                ? `ยกเลิกทั้งหมด (${selectable.length} ชิ้น)`
                : `เลือกทั้งหมดที่ผ่านแล้ว (${selectable.length} ชิ้น)`}
            </label>
          )}

          {selected.length > 0 && (
            <BulkPublishBar
              captionIds={selected}
              onDone={() => setSelectedIds([])}
            />
          )}

          <div className="flex flex-col gap-space-md">
            {items.map((caption) => (
              <CaptionRow
                key={caption.id}
                caption={caption}
                href={`/admin/${caption.id}`}
                select={
                  // ติ๊กได้เฉพาะชิ้นที่ "ผ่าน" เพราะมีแต่ชิ้นพวกนี้ที่กด "ลงแล้ว" ได้
                  caption.status === "approved" ? (
                    <label className="flex shrink-0 cursor-pointer items-center self-center p-1">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(caption.id)}
                        onChange={() => toggleSelected(caption.id)}
                        aria-label={`เลือก ${caption.title}`}
                        className="size-4 accent-primary"
                      />
                    </label>
                  ) : undefined
                }
                action={
                  <div className="flex shrink-0 items-center gap-space-xs">
                    {/* ชิ้นที่ผ่านแล้วมักค้างเพราะต้องเปิดเข้าไปถึงจะกด "ลงแล้ว" ได้
                        ให้กดจากรายการเลย จะได้ไม่ลืม */}
                    {caption.status === "approved" && (
                      <MarkPublishedButton captionId={caption.id} compact />
                    )}
                    <CopyLinkButton captionId={caption.id} />
                    <Link
                      href={`/admin/${caption.id}`}
                      className={buttonVariants({ variant: "ghost" })}
                    >
                      จัดการ
                    </Link>
                  </div>
                }
              />
            ))}
          </div>

          {status === ALL && counts.published > 0 && (
            <ShowPublishedButton
              count={counts.published}
              onClick={() => setStatus("published")}
            />
          )}
        </>
      )}
    </main>
  );
}

function ShowPublishedButton({ count, onClick }: { count: number; onClick: () => void }) {
  return (
    <Button type="button" variant="secondary" onClick={onClick} className="self-center">
      ดูที่ลงแล้ว ({count} ชิ้น)
    </Button>
  );
}

function FilterField({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-center gap-space-xs">
      <span className="text-label-sm text-on-surface-variant">{label}:</span>
      {children}
    </div>
  );
}
