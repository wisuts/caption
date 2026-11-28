import Link from "next/link";
import { BackToListLink } from "@/components/list-position";
import { notFound } from "next/navigation";
import { BrandBadges } from "@/components/brand-badge";
import { ChannelBadge } from "@/components/channel-badge";
import { StatusBadge } from "@/components/status-badge";
import { CaptionReader } from "@/components/caption-reader";
import { ReviewWorkspace } from "@/components/review-workspace";
import { CaptionImage } from "@/components/caption-image";
import { getCaptionByIdDb } from "@/lib/db/queries";
import {
  getLatestSubmittedVersion,
  getLastReviewedVersion,
} from "@/lib/caption-helpers";
import { formatThaiDate, formatThaiDateTime } from "@/lib/thai-date";
import type { ReviewNote } from "@/lib/types";

// หน้ารายละเอียดชิ้นงาน ฝั่งหัวหน้า/สาธารณะ (PRD 4.2) — ไม่ต้อง login
// ต้องดึงข้อมูลสดทุกครั้ง ห้าม cache แบบหน้า static เพราะข้อมูลเปลี่ยนบ่อย
export const dynamic = "force-dynamic";

export default async function ItemDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const caption = await getCaptionByIdDb(id);

  if (!caption) {
    notFound();
  }

  const latestVersion = getLatestSubmittedVersion(caption);
  const previousVersion = getLastReviewedVersion(caption);
  const canReview = caption.status === "pending_review";

  return (
    <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-space-lg px-gutter-desktop py-space-xl">
      {/* กลับไปหน้ารายการจุดเดิม (ตัวกรอง + ตำแหน่งที่เลื่อนไว้) */}
      <BackToListLink area="public" fallbackHref="/">
        ← ย้อนกลับ
      </BackToListLink>

      <div className="flex flex-col gap-space-md rounded-xl bg-surface-container-lowest p-space-lg shadow-sm">
        <div className="flex flex-wrap items-center gap-space-xs">
          <BrandBadges brands={caption.brands} />
          <ChannelBadge channel={caption.channel} />
          <StatusBadge status={caption.status} />
        </div>
        <h1 className="text-headline-lg text-on-surface">{caption.title}</h1>
        <div className="grid grid-cols-2 gap-space-md rounded-lg bg-surface-container-low/50 p-space-md sm:grid-cols-4">
          <Meta
            label="กำหนดลง"
            value={
              caption.scheduledDate
                ? formatThaiDate(caption.scheduledDate)
                : "ยังไม่กำหนด"
            }
          />
          <Meta label="ชื่อคนเขียน" value={caption.authorName} />
          <Meta
            label="ส่งตรวจล่าสุดเมื่อ"
            value={
              latestVersion
                ? formatThaiDateTime(latestVersion.submittedAt)
                : "ยังไม่เคยส่งตรวจ"
            }
          />
          <Meta label="เวอร์ชันปัจจุบัน" value={`v${latestVersion?.versionNumber ?? "-"}`} />
        </div>
      </div>

      {canReview && latestVersion ? (
        <ReviewWorkspace
          captionId={caption.id}
          versionNumber={latestVersion.versionNumber}
          text={latestVersion.text}
          versions={caption.versions}
          previousVersionNumber={previousVersion?.versionNumber}
          previousText={previousVersion?.text}
          previousNotes={previousVersion?.notes}
          imageUrl={caption.imageUrl}
        />
      ) : (
        <div className="flex flex-col gap-space-lg">
          <ImageSection
            imageUrl={caption.imageUrl}
            imageNotes={latestVersion?.notes ?? []}
          />

          {latestVersion ? (
            <CaptionReader
              versionNumber={latestVersion.versionNumber}
              text={latestVersion.text}
              versions={caption.versions}
              previousText={previousVersion?.text}
            />
          ) : (
            <section className="flex flex-col gap-space-md rounded-xl bg-surface-container-lowest p-space-lg shadow-sm">
              <h2 className="text-headline-sm text-on-surface">
                แคปชันเวอร์ชันส่งตรวจล่าสุด
              </h2>
              <p className="whitespace-pre-line rounded-lg bg-surface-container-low/40 p-space-lg text-body-lg text-on-surface">
                ยังไม่มีเวอร์ชันที่ส่งตรวจ
              </p>
            </section>
          )}
        </div>
      )}
    </main>
  );
}

function ImageSection({
  imageUrl,
  imageNotes = [],
}: {
  imageUrl: string | null;
  imageNotes?: ReviewNote[];
}) {
  return (
    <section className="flex flex-col gap-space-md rounded-xl bg-surface-container-lowest p-space-lg shadow-sm">
      <h2 className="text-headline-sm text-on-surface">รูปภาพประกอบแคปชัน</h2>
      {imageUrl ? (
        <CaptionImage imageUrl={imageUrl} imageNotes={imageNotes} />
      ) : (
        <p className="text-body-md text-on-surface-variant">ยังไม่ได้ใส่ลิงก์รูป</p>
      )}
    </section>
  );
}

function Meta({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col">
      <span className="text-label-sm uppercase tracking-wide text-on-surface-variant">
        {label}
      </span>
      <span className="text-headline-sm text-on-surface">{value}</span>
    </div>
  );
}
