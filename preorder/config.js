// 巨城限定預購 共用設定（前台 index.html、後台 admin.html）
export { firebaseConfig, SDK, esc, money } from "../shop/firebase-config.js";

// 品項：key 對應 pre_stock 與 Firestore 規則，不要改 key
export const ITEMS = [
  { key: "c_lemon",   name: "檸檬可麗露",       en: "Lemon Canelé",        unit: "組", cat: "可麗露", sub: "四入一組" },
  { key: "c_cinn",    name: "肉桂可麗露",       en: "Cinnamon Canelé",     unit: "組", cat: "可麗露", sub: "四入一組" },
  { key: "s_cheese",  name: "法國超人抹醬",     en: "Cheese & Butter Spread", unit: "罐", cat: "抹醬", sub: "起司奶油" },
  { key: "s_gangkou", name: "港口茶奶酥抹醬",   en: "Gangkou Tea Milk Butter Spread", unit: "罐", cat: "抹醬" }
];

export const DEFAULT_PRE = {
  open: true,
  cap: 5,                 // 每天每個品項的預訂上限
  from: "2026-12-03",     // 可取貨的第一天
  to: "2026-12-14",       // 可取貨的最後一天（只開週年慶兩週）
  lead: 1,                // 至少提前幾天預訂
  blocked: ["2026-12-04"], // 不開放預訂的取貨日
  prices: { c_lemon: 380, c_cinn: 380, s_cheese: 520, s_gangkou: 520 },
  // 檔期優惠：取貨日落在 from～to 才適用；price＝優惠價，bogo＝買一送一（每份多送一罐，不另佔名額）
  promos: [
    { key: "c_lemon",   from: "2026-12-03", to: "2026-12-14", price: 360, label: "週慶限定" },
    { key: "c_cinn",    from: "2026-12-03", to: "2026-12-14", price: 360, label: "週慶限定" },
    { key: "s_cheese",  from: "2026-12-03", to: "2026-12-06", bogo: true, label: "買一送一" },
    { key: "s_gangkou", from: "2026-12-07", to: "2026-12-10", bogo: true, label: "買一送一" }
  ],
  closedText: "這一輪預訂已經結束，謝謝你。歡迎直接到櫃上看看今天還有什麼。",
  place: "新竹巨城購物中心 4F　伯虎在二樓 BUT WHO 櫃位",
  slots: ["12:00–14:00", "14:00–16:00", "16:00–18:00", "18:00–20:00", "20:00–21:30"]
};

export const ymd = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
export const WD = "日一二三四五六";
export const dayLabel = s => { const d = new Date(s + "T00:00:00"); return `${d.getMonth()+1}/${d.getDate()}（${WD[d.getDay()]}）`; };
export const STATUS = { new: "已預訂", done: "已取貨", cancelled: "已取消" };

// 某天某品項的售價與優惠
export function priceOf(S, key, day){
  const base = Number(S.prices?.[key] ?? DEFAULT_PRE.prices[key]) || 0;
  const p = (S.promos || DEFAULT_PRE.promos).find(x => x.key === key && day && x.from <= day && day <= x.to);
  if (!p) return { price: base, orig: null, label: "", bogo: false };
  return { price: p.price ?? base, orig: p.price != null && p.price < base ? base : null, label: p.label || "", bogo: !!p.bogo, from: p.from, to: p.to };
}
export const md = s => { const d = new Date(s + "T00:00:00"); return `${d.getMonth()+1}/${d.getDate()}`; };
