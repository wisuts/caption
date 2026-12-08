import { CaptionThumbnail } from "@/components/caption-thumbnail";
import { parseImageUrls } from "@/lib/image-url";
import { orderNotesByPosition } from "@/lib/order-notes-by-position";
import type { CaptionVersion } from "@/lib/types";

/**
 * รายการคอมเมนต์ของหัวหน้า แบบอ่านอย่างเดียว สำหรับหน้ารายละเอียดฝั่งเจ้าของ
 *
 * เดิมหน้านี้โชว์คอมเมนต์รูปเฉพาะใต้รูปที่ลิงก์ตรงกันเป๊ะ พอเปลี่ยนรูปหรือส่งรอบใหม่
 * คอมเมนต์ก็หายไปจากหน้า ต้องกดเข้าหน้าแก้ไขถึงจะเห็น — รายการนี้โชว์ครบทุกข้อเสมอ
 * คอมเมนต์รูปมีรูปย่อของรูปที่ถูกคอมเมนต์ติดไว้ จะได้รู้ว่าพูดถึงรูปไหน
 */
export function ReviewNotesList({
  version,
  currentImageUrl,
}: {
  version: CaptionVersion;
  currentImageUrl: string | null;
}) {
  const currentImages = parseImageUrls(currentImageUrl);
  const ordered = orderNotesByPosition(version.text, version.notes);

  function imageLabel(url: string) {
    const i = currentImages.indexOf(url);
    if (i === -1) return "รูปเดิม (เปลี่ยนรูปไปแล้ว)";
    return currentImages.length > 1 ? `รูปที่ ${i + 1}` : "รูปประกอบ";
  }

  return (
    <section className="flex flex-col gap-space-sm rounded-xl bg-surface-container-lowest p-space-lg shadow-sm">
      <h2 className="text-headline-sm text-on-surface">
        คอมเมนต์จากหัวหน้า (v{version.versionNumber})
      </h2>
      <ul className="flex flex-col gap-space-xs">
        {ordered.map(({ index, original: note }) => (
          <li
            key={note.id}
            className="flex items-start gap-space-xs rounded-lg bg-surface-container-low p-space-sm"
          >
            {index != null ? (
              <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-amber-600 text-[11px] font-bold text-white">
                {index}
              </span>
            ) : note.imageUrl ? (
              <span className="mt-0.5 shrink-0 rounded bg-primary-fixed px-1.5 text-label-sm text-on-primary-fixed">
                รูป
              </span>
            ) : (
              <span className="mt-0.5 shrink-0 rounded bg-surface-container-high px-1.5 text-label-sm text-on-surface-variant">
                รวม
              </span>
            )}
            <div className="flex min-w-0 flex-col gap-1">
              {note.quotedText && (
                <span className="w-fit rounded bg-amber-200 px-1.5 py-0.5 text-label-sm text-amber-950">
                  “{note.quotedText}”
                </span>
              )}
              {note.imageUrl && (
                <div className="flex items-center gap-space-xs">
                  <CaptionThumbnail imageUrl={note.imageUrl} />
                  <span className="text-label-sm font-semibold text-on-surface-variant">
                    {imageLabel(note.imageUrl)}
                  </span>
                </div>
              )}
              <span className="text-body-sm italic text-on-surface">{note.note}</span>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
