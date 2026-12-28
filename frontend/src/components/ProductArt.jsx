// Simple drawings used when a product has no real photo. Picked by name first, then by category.
const S = 'var(--art-screen)', D = 'var(--art-dark)', L = 'var(--art-light)', A = 'var(--art-accent)'

const ART = {
  laptop: <><rect x="50" y="32" width="100" height="66" rx="5" fill={D} /><rect x="55" y="37" width="90" height="56" rx="2" fill={S} /><path d="M36 100h128l-6 10H42z" fill={L} /></>,
  phone: <><rect x="73" y="20" width="54" height="108" rx="10" fill={D} /><rect x="77" y="24" width="46" height="100" rx="7" fill={S} /><circle cx="100" cy="31" r="2.5" fill={D} /></>,
  tablet: <><rect x="42" y="30" width="116" height="86" rx="8" fill={D} /><rect x="48" y="36" width="104" height="74" rx="3" fill={S} /></>,
  watch: <><path d="M84 18h32l4 30H80zM80 102h40l-4 30H84z" fill={L} /><rect x="70" y="44" width="60" height="62" rx="16" fill={D} /><rect x="76" y="50" width="48" height="50" rx="11" fill={S} /><path d="M100 62v14l9 6" fill="none" stroke={D} strokeWidth="4" strokeLinecap="round" /></>,
  monitor: <><path d="M90 98h20v18H90z" fill={L} /><rect x="70" y="114" width="60" height="7" rx="3.5" fill={L} /><rect x="36" y="26" width="128" height="76" rx="6" fill={D} /><rect x="41" y="31" width="118" height="66" rx="2" fill={S} /></>,
  speaker: <><rect x="66" y="22" width="68" height="106" rx="10" fill={D} /><circle cx="100" cy="50" r="13" fill={L} /><circle cx="100" cy="94" r="24" fill={L} /><circle cx="100" cy="94" r="11" fill={A} /></>,
  soundbar: <><rect x="24" y="62" width="152" height="28" rx="9" fill={D} /><circle cx="46" cy="76" r="8" fill={L} /><circle cx="154" cy="76" r="8" fill={L} /><path d="M72 76h56" stroke={A} strokeWidth="4" strokeLinecap="round" /></>,
  earbuds: <><path d="M64 44a16 16 0 0 1 30 8v44a7 7 0 0 1-14 0V68a16 16 0 0 1-16-24zM136 44a16 16 0 0 0-30 8v44a7 7 0 0 0 14 0V68a16 16 0 0 0 16-24z" fill={D} /><circle cx="76" cy="52" r="6" fill={A} /><circle cx="124" cy="52" r="6" fill={A} /></>,
  headphones: <><path d="M56 92V76a44 44 0 0 1 88 0v16" fill="none" stroke={D} strokeWidth="10" /><rect x="44" y="80" width="26" height="42" rx="11" fill={A} /><rect x="130" y="80" width="26" height="42" rx="11" fill={A} /></>,
  microphone: <><rect x="82" y="20" width="36" height="62" rx="18" fill={D} /><path d="M70 62v6a30 30 0 0 0 60 0v-6M100 98v22M76 122h48" fill="none" stroke={L} strokeWidth="7" strokeLinecap="round" /><path d="M90 42h20M90 54h20" stroke={A} strokeWidth="4" strokeLinecap="round" /></>,
  mouse: <><rect x="70" y="24" width="60" height="100" rx="30" fill={D} /><path d="M100 26v36" stroke={L} strokeWidth="3" /><rect x="95" y="42" width="10" height="20" rx="5" fill={A} /></>,
  keyboard: <><rect x="28" y="46" width="144" height="58" rx="8" fill={D} />{[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <g key={i} fill={i === 7 ? A : S}><rect x={37 + i * 16} y="54" width="12" height="11" rx="2" /><rect x={37 + i * 16} y="69" width="12" height="11" rx="2" /></g>)}<rect x="69" y="85" width="62" height="11" rx="2" fill={S} /></>,
  power: <><rect x="68" y="24" width="64" height="102" rx="11" fill={D} /><path d="M104 46 86 78h13l-4 26 19-34h-13z" fill={A} /></>,
  storage: <><rect x="56" y="34" width="88" height="80" rx="10" fill={D} /><path d="M70 52h34M70 64h22" stroke={L} strokeWidth="4" strokeLinecap="round" /><circle cx="128" cy="98" r="5" fill={A} /></>,
  hub: <><path d="M100 14v36" stroke={L} strokeWidth="7" /><rect x="36" y="50" width="128" height="46" rx="9" fill={D} /><rect x="50" y="66" width="24" height="13" rx="2" fill={S} /><rect x="82" y="66" width="24" height="13" rx="2" fill={S} /><rect x="116" y="68" width="16" height="9" rx="4.5" fill={S} /><circle cx="148" cy="73" r="4" fill={A} /></>,
  webcam: <><path d="M84 96h32l10 26H74z" fill={L} /><rect x="50" y="34" width="100" height="62" rx="26" fill={D} /><circle cx="100" cy="65" r="21" fill={S} /><circle cx="100" cy="65" r="10" fill={D} /><circle cx="134" cy="65" r="4" fill={A} /></>,
  stand: <><path d="m52 58 96-24 4 10-96 24z" fill={D} /><path d="m112 50-34 66M66 118h76" stroke={L} strokeWidth="9" strokeLinecap="round" /></>,
  backpack: <><path d="M84 34a16 16 0 0 1 32 0" fill="none" stroke={L} strokeWidth="7" /><rect x="58" y="32" width="84" height="94" rx="24" fill={D} /><rect x="70" y="78" width="60" height="38" rx="8" fill={L} /><path d="M80 90h40" stroke={A} strokeWidth="4" strokeLinecap="round" /></>,
  box: <><path d="M100 26 152 48v54l-52 24-52-24V48z" fill={D} /><path d="m48 48 52 24 52-24M100 72v54" fill="none" stroke={S} strokeWidth="4" /></>,
}
const BY_NAME = [
  [/backpack|balo/i, 'backpack'], [/stand|giá đỡ/i, 'stand'], [/soundbar/i, 'soundbar'], [/earbud/i, 'earbuds'],
  [/headphone|tai nghe/i, 'headphones'], [/micro/i, 'microphone'], [/mouse|chuột/i, 'mouse'], [/keyboard|bàn phím/i, 'keyboard'],
  [/charger|power bank|sạc/i, 'power'], [/ssd/i, 'storage'], [/hub/i, 'hub'], [/webcam/i, 'webcam'],
]
const BY_CATEGORY = { Laptop: 'laptop', Phone: 'phone', Tablet: 'tablet', Smartwatch: 'watch', Monitor: 'monitor', Audio: 'speaker' }

export default function ProductArt({ product }) {
  const key = BY_NAME.find(([re]) => re.test(product.name))?.[1] || BY_CATEGORY[product.category?.name] || 'box'
  return <svg className={`photo art`} viewBox="0 0 200 150" role="img" aria-label={product.name}>{ART[key]}</svg>
}
