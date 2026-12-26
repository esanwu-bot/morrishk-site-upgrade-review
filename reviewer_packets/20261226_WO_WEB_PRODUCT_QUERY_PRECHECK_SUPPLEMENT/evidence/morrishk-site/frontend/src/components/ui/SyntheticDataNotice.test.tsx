import { describe, expect, it } from "vitest";

import { renderToStaticMarkup } from "react-dom/server";
import { NextIntlClientProvider } from "next-intl";
import { SyntheticDataNotice } from "./SyntheticDataNotice";
import en from "@/messages/en.json";
import de from "@/messages/de.json";
import ja from "@/messages/ja.json";

const MESSAGES = { en, de, ja } as const;

function renderWithLocale(locale: keyof typeof MESSAGES, dataSource?: Parameters<typeof SyntheticDataNotice>[0]["dataSource"]) {
  return renderToStaticMarkup(
    <NextIntlClientProvider locale={locale} messages={MESSAGES[locale]}>
      <SyntheticDataNotice dataSource={dataSource} />
    </NextIntlClientProvider>,
  );
}

describe("SyntheticDataNotice", () => {
  it("展示固定 SYNTHETIC DATA / NOT LIVE DSBIT 徽标与 role=status", () => {
    const html = renderWithLocale("en", {
      provider: "mock",
      synthetic: true,
      fetched_at: "2026-12-25T00:00:00Z",
      mapping_version: "v4-mapper-1.0",
      cache_status: "miss",
    });
    expect(html).toContain("SYNTHETIC DATA / NOT LIVE DSBIT");
    expect(html).toContain('role="status"');
    expect(html).toContain("v4-mapper-1.0");
  });

  it("de 与 ja 本地化说明使用真实译文（非英文占位冒充）", () => {
    const enHtml = renderWithLocale("en");
    const deHtml = renderWithLocale("de");
    const jaHtml = renderWithLocale("ja");
    expect(deHtml).toContain(de.synthetic.notice);
    expect(jaHtml).toContain(ja.synthetic.notice);
    expect(de.synthetic.notice).not.toBe(en.synthetic.notice);
    expect(ja.synthetic.notice).not.toBe(en.synthetic.notice);
    expect(deHtml).toContain("SYNTHETIC DATA / NOT LIVE DSBIT");
    expect(jaHtml).toContain("SYNTHETIC DATA / NOT LIVE DSBIT");
    expect(enHtml).toContain(en.synthetic.notice);
  });
});
