import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame as useRelFrame, useVideoConfig} from 'remotion';
import '@fontsource/be-vietnam-pro/600.css';
import '@fontsource/be-vietnam-pro/700.css';
import '@fontsource/be-vietnam-pro/800.css';
import '@fontsource/be-vietnam-pro/900.css';
// Dữ liệu từng video: chép video.example.json thành src/video.json rồi sửa; captions.json do scripts/chia_phu_de.py tạo
import V from './video.json';
import CAPS from './captions.json';

// Style "Giấy nhàu 3 vùng" — nền giấy trắng nhàu, vùng chữ trên · vùng nội dung giữa · phụ đề 1 dòng.
// Mốc tuyệt đối: frame trong Sequence + điểm bắt đầu của Sequence (truyền qua context)
const Off = React.createContext(0);
const useCurrentFrame = () => useRelFrame() + React.useContext(Off);

export const FPS = 30;
export const DURATION: number = (V as any).duration;
const F = (s: number) => Math.round(s * FPS);

const C = {bg: '#F7F7F8', ink: '#111111', purple: '#6864AE', pink: '#FF24A0', line: '#D9D8D3', soft: '#6B6B70', grey: '#8B8B94', card: '#FFFFFF', fill: '#6864AE', ...((V as any).colors || {})};
const FONT = '"Be Vietnam Pro", sans-serif';
// từ khoá: chữ trắng trên khối hồng
const kwStyle = (): React.CSSProperties => ({background: C.pink, color: '#fff', borderRadius: 10, padding: '0 12px'});

type Mark = {s: number; e: number; l: number; t: number; w: number; h: number};
type Block =
	| {kind: 'speaker'; s: number; e: number}
	| {kind: 'screen'; s: number; e: number; src: string; w: number; h: number; marks?: Mark[]; enter?: boolean; from?: number; tag?: string}
	| {kind: 'dg'; s: number; e: number; id: string}
	| {kind: 'cta'; s: number; e: number; big: string; small?: string};
const BLOCKS: Block[] = (V as any).blocks;
const TOPS: {s: number; e: number; small: string; big: string; title?: boolean}[] = (V as any).tops;
const SFX: {at: number; src: string; vol: number; dur?: number}[] = (V as any).sfx || [];
const DIAGRAMS: Record<string, any> = (V as any).diagrams || {};

// ---------------- tiện ích ----------------
const useIn = (startSec: number, dur = 10) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return spring({frame: f - F(startSec), fps, config: {damping: 200}, durationInFrames: dur});
};
const Rich: React.FC<{text: string}> = ({text}) => (
	<>
		{text.split('|').map((line, li) => (
			<React.Fragment key={li}>
				{li > 0 && <br />}
				{line.split('*').map((p, i) =>
					i % 2 ? (
						<span key={i} style={kwStyle()}>{p}</span>
					) : (
						<span key={i}>{p}</span>
					),
				)}
			</React.Fragment>
		))}
	</>
);

// ---------------- vùng trên ----------------
const Top: React.FC<{t: (typeof TOPS)[number]}> = ({t}) => {
	const p = useIn(t.s, 8);
	return (
		<div style={{position: 'absolute', left: 65, right: 65, top: 110, height: 392, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', alignItems: 'center', textAlign: 'center', gap: 16, opacity: p}}>
			{t.small && <div style={{fontWeight: 700, fontSize: 34, letterSpacing: '0.06em', textTransform: 'uppercase', color: C.purple}}>{t.small}</div>}
			<div style={{fontWeight: 800, fontSize: t.title ? 74 : 70, lineHeight: 1.18, letterSpacing: '-0.015em', color: t.title ? C.purple : C.ink, textWrap: 'balance' as any}}>
				<Rich text={t.big} />
			</div>
		</div>
	);
};

// ---------------- vùng giữa ----------------
const MID = {l: 43, t: 538, w: 994, h: 883};
const Enter: React.FC<{s: number; anim: boolean; children: React.ReactNode}> = ({s, anim, children}) => {
	const p = useIn(s, 11);
		return <div style={{position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', opacity: anim ? Math.min(1, p * 1.2) : 1}}>{children}</div>;
};

const Speaker: React.FC<{s: number}> = ({s}) => (
	<div style={{width: 994, height: 559, borderRadius: 18, overflow: 'hidden'}}>
		<Sequence from={0} layout="none">
			<OffthreadVideo src={staticFile('speaker.mp4')} startFrom={F(s)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
		</Sequence>
	</div>
);

const MarkBox: React.FC<{m: Mark}> = ({m}) => {
	const p = useIn(m.s, 8);
	const f = useCurrentFrame();
	if (f < F(m.s) || f >= F(m.e)) return null;
		return (
		<div style={{position: 'absolute', left: `${m.l}%`, top: `${m.t}%`, width: `${m.w}%`, height: `${m.h}%`, border: `5px solid ${C.pink}`, borderRadius: 12, opacity: p}} />
	);
};

const Screen: React.FC<{b: Extract<Block, {kind: 'screen'}>}> = ({b}) => {
	const k = Math.min(994 / b.w, 864 / b.h);
	// nhãn đặt trong khung màn hình, góc trên trái
	const w = Math.round(b.w * k), h = Math.round(b.h * k);
	return (
		<div style={{position: 'relative', width: w, height: h, borderRadius: 16, overflow: 'hidden', background: '#fff', boxShadow: `0 0 0 2px ${C.line}`}}>
			<OffthreadVideo src={staticFile(b.src)} startFrom={F(b.from || 0)} muted style={{width: '100%', height: '100%'}} />
			{b.tag && <div style={{position: 'absolute', left: 18, top: 18, background: C.purple, color: '#fff', fontWeight: 800, fontSize: 34, padding: '8px 20px', borderRadius: 12}}>{b.tag}</div>}
			{(b.marks || []).map((m, i) => <MarkBox key={i} m={m} />)}
		</div>
	);
};

// ---------------- sơ đồ ----------------
const card: React.CSSProperties = {background: C.card, border: `2px solid ${C.line}`, borderRadius: 20};
const Ic: React.FC<{bg: string; t: string}> = ({bg, t}) => (
	<i style={{width: 66, height: 66, borderRadius: 17, display: 'inline-grid', placeItems: 'center', fontStyle: 'normal', fontWeight: 800, fontSize: 36, color: '#fff', background: bg, flex: 'none'}}>{t}</i>
);
const Pop: React.FC<{at: number; style: React.CSSProperties; children: React.ReactNode}> = ({at, style, children}) => {
	const p = useIn(at, 9);
	return <div style={{...style, opacity: p}}>{children}</div>;
};

// ---------- icon vẽ tay (SVG đơn giản, không emoji) ----------
const Svg: React.FC<{size?: number; children: React.ReactNode}> = ({size = 120, children}) => (
	<svg width={size} height={size} viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round">{children}</svg>
);
const IconCursor = () => <Svg><path d="M14 8 L34 26 L25 27 L30 38 L25 40 L20 29 L14 35 Z" fill="#fff" stroke="none" /></Svg>;
const IconKeys = () => (
	<Svg><rect x="5" y="13" width="38" height="22" rx="4" />{[11, 18, 25, 32, 38].map((x) => <path key={x} d={`M${x} 20 h0.5`} strokeWidth={4} />)}<path d="M15 28 h18" /></Svg>
);
const IconCamera = () => (
	<Svg><path d="M7 16 h8 l3-5 h12 l3 5 h8 v21 H7 Z" /><circle cx="24" cy="26" r="7" /></Svg>
);
const IconSpark = () => (
	<Svg><path d="M24 6 L27 19 L40 22 L27 25 L24 38 L21 25 L8 22 L21 19 Z" fill="#fff" stroke="none" /><path d="M38 34 l1.5 4 l4 1.5 l-4 1.5 l-1.5 4 l-1.5-4 l-4-1.5 l4-1.5 Z" fill="#fff" stroke="none" /></Svg>
);
const IconDownload = () => <Svg><path d="M24 8 v20 M15 20 l9 9 l9-9 M10 38 h28" /></Svg>;
const IconPage = () => <Svg><rect x="8" y="8" width="32" height="32" rx="4" /><path d="M8 16 h32 M14 24 h20 M14 31 h12" /></Svg>;
const IconType = () => <Svg><rect x="5" y="14" width="38" height="20" rx="10" /><path d="M14 24 h14 M33 19 l5 5 l-5 5" /></Svg>;

const BrandTile: React.FC<{bg: string; children: React.ReactNode}> = ({bg, children}) => (
	<div style={{width: 150, height: 150, borderRadius: 36, background: bg, display: 'grid', placeItems: 'center', boxShadow: bg === '#fff' ? `0 0 0 3px ${C.line}` : undefined}}>{children}</div>
);
const LogoFB = () => <BrandTile bg="#1877F2"><span style={{fontFamily: 'Arial, sans-serif', fontWeight: 900, fontSize: 112, color: '#fff', marginTop: 18}}>f</span></BrandTile>;
const LogoThreads = () => <BrandTile bg="#111"><span style={{fontFamily: 'Arial, sans-serif', fontWeight: 700, fontSize: 96, color: '#fff'}}>@</span></BrandTile>;
const LogoMaps = () => (
	<BrandTile bg="#fff"><svg width="92" height="92" viewBox="0 0 48 48"><path d="M24 4 C15 4 9 11 9 19 C9 31 24 44 24 44 C24 44 39 31 39 19 C39 11 33 4 24 4 Z" fill="#EA4335" /><circle cx="24" cy="19" r="6" fill="#fff" /></svg></BrandTile>
);
const LogoRival = () => (
	<BrandTile bg="#6864AE"><svg width="84" height="84" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth={3.4} strokeLinecap="round"><circle cx="24" cy="24" r="17" /><circle cx="24" cy="24" r="9" /><circle cx="24" cy="24" r="2" fill="#fff" /></svg></BrandTile>
);

// ---------- dụng cụ vẽ sơ đồ ----------
const useP = (at: number, dur = 12) => {
	const f = useCurrentFrame();
	return interpolate(f, [F(at), F(at) + dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};
const Label: React.FC<{children: React.ReactNode; dim?: boolean}> = ({children, dim}) => (
	<div style={{fontWeight: 700, fontSize: 40, color: dim ? C.soft : C.ink, textAlign: 'center', lineHeight: 1.15, whiteSpace: 'nowrap'}}>{children}</div>
);
const Arrow: React.FC<{at: number; h?: number}> = ({at, h = 90}) => {
	const p = useP(at, 10);
	return (
		<svg width="40" height={h} viewBox={`0 0 40 ${h}`} style={{display: 'block', margin: '0 auto'}}>
			<line x1="20" y1="0" x2="20" y2={(h - 18) * p} stroke="#9C9B95" strokeWidth="5" strokeLinecap="round" />
			{p > 0.9 && <path d={`M8 ${h - 22} L20 ${h - 4} L32 ${h - 22}`} fill="none" stroke="#9C9B95" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />}
		</svg>
	);
};

const LogoAds = () => (
	<BrandTile bg="#0866FF"><svg width="96" height="96" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth={4} strokeLinecap="round"><path d="M8 30 C8 18 14 14 18 14 C24 14 28 34 34 34 C38 34 40 30 40 26 C40 20 36 14 30 14 C24 14 20 34 14 34 C10 34 8 32 8 30 Z" /></svg></BrandTile>
);
const LOGOS: Record<string, () => JSX.Element> = {facebook: LogoFB, threads: LogoThreads, maps: LogoMaps, target: LogoRival, ads: LogoAds};
const IconAds = () => <Svg><path d="M8 30 C8 18 14 14 18 14 C24 14 28 34 34 34 C38 34 40 30 40 26 C40 20 36 14 30 14 C24 14 20 34 14 34 C10 34 8 32 8 30 Z" /></Svg>;
const IconVideo = () => <Svg><rect x="6" y="12" width="26" height="24" rx="4" /><path d="M32 20 l10 -6 v20 l-10 -6 Z" /></Svg>;
const IconSearch = () => <Svg><circle cx="21" cy="21" r="12" /><path d="M30 30 L41 41" /></Svg>;
const IconGlobe = () => <Svg><circle cx="24" cy="24" r="17" /><path d="M7 24 h34 M24 7 c-7 8 -7 26 0 34 M24 7 c7 8 7 26 0 34" /></Svg>;
const IconLock = () => <Svg><rect x="10" y="22" width="28" height="20" rx="4" /><path d="M16 22 v-6 a8 8 0 0 1 16 0 v6" /></Svg>;
const ICONS: Record<string, () => JSX.Element> = {cursor: IconCursor, keys: IconKeys, camera: IconCamera, spark: IconSpark, download: IconDownload, page: IconPage, type: IconType, ads: IconAds, video: IconVideo, search: IconSearch, globe: IconGlobe, lock: IconLock};
const LetterTile: React.FC<{t: string}> = ({t}) => <BrandTile bg={C.purple}><span style={{fontWeight: 900, fontSize: 80, color: '#fff'}}>{t.slice(0, 1).toUpperCase()}</span></BrandTile>;

// Kiểu "hub": 1 tâm (kính lúp) + 3–6 nguồn xung quanh, mỗi nguồn hiện đúng lúc nói
// {"type":"hub","centerAt":11.8,"items":[{"at":12.5,"logo":"facebook","label":"Facebook"}, ...]}
const Hub: React.FC<{d: any}> = ({d}) => {
	const f = useCurrentFrame();
	const n = d.items.length, R = n === 5 ? 320 : 330, cx = 450, cy = n === 5 ? 380 : 430;
	const items = d.items.map((it: any, i: number) => ({...it, a: n === 4 ? [-135, -45, 135, 45][i] : n === 5 ? [-145, -35, 155, 25, 90][i] : -90 + (360 / n) * i}));
	return (
		<div style={{position: 'relative', width: 900, height: 860}}>
			<svg width="900" height="860" style={{position: 'absolute', inset: 0}}>
				{items.map((it: any, i: number) => {
					const p = interpolate(f, [F(it.at) - 6, F(it.at) + 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
					const x = cx + Math.cos((it.a * Math.PI) / 180) * R * p, y = cy + Math.sin((it.a * Math.PI) / 180) * R * p;
					return <line key={i} x1={cx} y1={cy} x2={x} y2={y} stroke="#BDBCB6" strokeWidth="5" strokeLinecap="round" />;
				})}
			</svg>
			<Pop at={d.centerAt ?? items[0].at - 0.6} style={{position: 'absolute', left: cx, top: cy, transform: 'translate(-50%,-50%)', width: 230, height: 230, borderRadius: 115, background: C.fill, display: 'grid', placeItems: 'center'}}>
				<svg width="110" height="110" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round"><circle cx="21" cy="21" r="12" /><path d="M30 30 L41 41" /></svg>
			</Pop>
			{items.map((it: any, i: number) => {
				const x = cx + Math.cos((it.a * Math.PI) / 180) * R, y = cy + Math.sin((it.a * Math.PI) / 180) * R;
				const L = LOGOS[it.logo];
				return (
					<Pop key={i} at={it.at} style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%,-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
						{L ? <L /> : <LetterTile t={it.label} />}
						<Label>{it.label}</Label>
					</Pop>
				);
			})}
		</div>
	);
};

// Kiểu "pipeline": trang web → (chụp) → AI → (tổng hợp) → bảng kết quả
// {"type":"pipeline","startAt":43.5,"capture":{"at":50.2,"label":"chụp màn hình"},"ai":{"at":52,"label":"AI tổng hợp"},"resultAt":55.2}
const Browser: React.FC<{at: number}> = ({at}) => {
	const f = useCurrentFrame();
	const t = (f - F(at)) / 30;
	const cx = 300 + Math.sin(t * 1.6) * 120, cy = 120 + Math.cos(t * 1.1) * 40;
	return (
		<div style={{position: 'relative', width: 560, height: 260, borderRadius: 22, background: '#FFFFFF', border: `3px solid ${C.line}`, overflow: 'hidden'}}>
			<div style={{height: 44, background: '#F1F0EC', display: 'flex', alignItems: 'center', gap: 10, padding: '0 18px'}}>
				{['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <i key={c} style={{width: 14, height: 14, borderRadius: 7, background: c}} />)}
				<div style={{marginLeft: 16, flex: 1, height: 20, borderRadius: 10, background: '#E2E1DC'}} />
			</div>
			{[0, 1, 2].map((r) => (
				<div key={r} style={{position: 'absolute', left: 28, top: 72 + r * 58, display: 'flex', gap: 14, alignItems: 'center'}}>
					<i style={{width: 40, height: 40, borderRadius: 10, background: '#E2E1DC'}} />
					<i style={{width: 300 - r * 60, height: 16, borderRadius: 8, background: '#E2E1DC'}} />
				</div>
			))}
			<div style={{position: 'absolute', left: cx, top: cy}}>
				<svg width="48" height="48" viewBox="0 0 48 48"><path d="M10 6 L34 26 L24 27 L29 39 L24 41 L19 29 L10 36 Z" fill="#fff" stroke="#000" strokeWidth="2" /></svg>
			</div>
		</div>
	);
};
const Bars: React.FC<{rows: number; width: number; rich?: boolean; max?: number}> = ({rows, width, rich = true, max}) => (
	<div style={{width, borderRadius: 22, background: '#FFFFFF', border: `3px solid ${rich && max ? C.fill : C.line}`, padding: '22px 22px', display: 'grid', gap: 15}}>
		{Array.from({length: max || rows}).map((_, r) => (
			<div key={r} style={{display: 'flex', gap: 12, alignItems: 'center', opacity: r < rows ? 1 : 0}}>
				<i style={{flex: 1, height: 19, borderRadius: 10, background: rich ? '#D9D7EE' : '#E2E1DC'}} />
				{rich && <i style={{width: 70, height: 19, borderRadius: 10, background: C.fill}} />}
				{rich && <i style={{width: 52, height: 19, borderRadius: 10, background: C.pink}} />}
			</div>
		))}
	</div>
);
const Pipeline: React.FC<{d: any}> = ({d}) => (
	<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
		<Pop at={d.startAt} style={{}}><Browser at={d.startAt} /></Pop>
		<div style={{display: 'flex', alignItems: 'center', gap: 22, marginLeft: 210}}>
			<Arrow at={d.capture.at - 0.2} h={110} />
			<Pop at={d.capture.at} style={{display: 'flex', alignItems: 'center', gap: 14}}>
				<div style={{width: 76, height: 76, borderRadius: 38, background: '#111111', display: 'grid', placeItems: 'center'}}><svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth="3.5" strokeLinejoin="round"><path d="M7 16 h8 l3-5 h12 l3 5 h8 v21 H7 Z" /><circle cx="24" cy="26" r="7" /></svg></div>
				<Label>{d.capture.label}</Label>
			</Pop>
		</div>
		<Pop at={d.ai.at} style={{}}>
			<div style={{width: 150, height: 150, borderRadius: 75, background: d.ai.color || '#D97757', display: 'grid', placeItems: 'center'}}><IconSpark /></div>
		</Pop>
		<div style={{display: 'flex', alignItems: 'center', gap: 22, marginLeft: 180}}>
			<Arrow at={(d.resultAt ?? d.ai.at + 2) - 0.6} h={100} />
			<Pop at={(d.resultAt ?? d.ai.at + 2) - 0.4} style={{}}><Label>{d.ai.label}</Label></Pop>
		</div>
		<Pop at={d.resultAt ?? d.ai.at + 2} style={{}}><Bars rows={4} width={560} /></Pop>
	</div>
);

// Kiểu "compare": 2 danh sách đặt cạnh nhau — bên ít dòng, bên đầy dòng
// {"type":"compare","left":{"at":94.8,"title":"Chat thường","rows":3,"note":"vài quán"},"right":{"at":95.4,"title":"Claude Extension","rows":9,"note":"gần đủ, có link + follow"}}
const Compare: React.FC<{d: any}> = ({d}) => (
	<div style={{display: 'flex', gap: 40, alignItems: 'flex-start'}}>
		{[d.left, d.right].map((s: any, i: number) => (
			<Pop key={i} at={s.at} style={{width: 430, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
				<Label dim={i === 0}>{s.title}</Label>
				<Bars rows={s.rows} width={430} rich={i === 1} max={9} />
				<Label dim={i === 0}>{s.note}</Label>
			</Pop>
		))}
	</div>
);

// Kiểu "steps": 2–4 bước nối mũi tên, bước đang nói tô tím
// {"type":"steps","items":[{"at":102.6,"icon":"download","label":"Cài extension"}, ...]}
const Steps: React.FC<{d: any}> = ({d}) => {
	const f = useCurrentFrame();
	const steps = d.items;
	return (
		<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			{steps.map((s: any, i: number) => {
				const on = f >= F(s.at) && (i === steps.length - 1 || f < F(steps[i + 1].at));
				const I = ICONS[s.icon] || IconPage;
				return (
					<React.Fragment key={i}>
						{i > 0 && <Arrow at={s.at - 0.3} h={80} />}
						<Pop at={s.at} style={{display: 'flex', alignItems: 'center', gap: 34, width: 640}}>
							<div style={{width: 170, height: 170, borderRadius: 85, flex: 'none', background: on ? C.fill : '#111111', display: 'grid', placeItems: 'center', position: 'relative'}}>
								<I />
								<b style={{position: 'absolute', top: -6, left: -6, width: 58, height: 58, borderRadius: 29, background: C.pink, color: '#fff', fontWeight: 900, fontSize: 34, display: 'grid', placeItems: 'center'}}>{i + 1}</b>
							</div>
							<div style={{fontWeight: 800, fontSize: 62, color: C.ink}}>{s.label}</div>
						</Pop>
					</React.Fragment>
				);
			})}
		</div>
	);
};

// Kiểu "swap": cách cũ (gạch đi) → cách mới
// {"type":"swap","a":{"at":24.9,"label":"Báo cáo thị trường","tag":"đắt"},"strikeAt":25.9,"b":{"at":28.4,"label":"Nguồn công khai","tag":"miễn phí"}}
const SwapCard: React.FC<{label: string; tag: string; icon: React.ReactNode; good?: boolean; strike?: number}> = ({label, tag, icon, good, strike = 0}) => (
	<div style={{position: 'relative', width: 860, display: 'flex', alignItems: 'center', gap: 32, background: '#fff', border: `3px solid ${good ? C.fill : C.line}`, borderRadius: 30, padding: '34px 40px'}}>
		<div style={{width: 150, height: 150, borderRadius: 36, flex: 'none', background: good ? C.fill : '#111', display: 'grid', placeItems: 'center'}}>{icon}</div>
		<div style={{display: 'grid', gap: 12}}>
			<div style={{fontWeight: 800, fontSize: 50, color: C.ink, lineHeight: 1.1, whiteSpace: 'nowrap'}}>{label}</div>
			<div style={{justifySelf: 'start', fontWeight: 800, fontSize: 40, padding: '4px 18px', borderRadius: 10, background: good ? C.pink : '#EDECE8', color: good ? '#fff' : C.soft}}>{tag}</div>
		</div>
		{strike > 0 && <div style={{position: 'absolute', left: 30, top: '50%', height: 9, width: `${(860 - 60) * strike}px`, background: C.pink, borderRadius: 5, transform: 'rotate(-4deg)'}} />}
	</div>
);
const Swap: React.FC<{d: any}> = ({d}) => {
	const st = useP(d.strikeAt, 10);
	return (
		<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
			<Pop at={d.a.at} style={{}}><SwapCard label={d.a.label} tag={d.a.tag} icon={<IconPage />} strike={st} /></Pop>
			<Arrow at={d.b.at - 0.3} h={120} />
			<Pop at={d.b.at} style={{}}><SwapCard label={d.b.label} tag={d.b.tag} icon={<svg width="110" height="110" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth="3.5" strokeLinecap="round"><circle cx="24" cy="24" r="17" /><path d="M7 24 h34 M24 7 c-7 8 -7 26 0 34 M24 7 c7 8 7 26 0 34" /></svg>} good /></Pop>
		</div>
	);
};

const Cta: React.FC<{b: any}> = ({b}) => (
	<Pop at={b.s} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34, textAlign: 'center'}}>
		<div style={{width: 170, height: 170, borderRadius: 44, background: C.fill, display: 'grid', placeItems: 'center'}}>
			<svg width="96" height="96" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth="4" strokeLinejoin="round"><path d="M12 6 h24 v36 l-12 -9 l-12 9 Z" /></svg>
		</div>
		<div style={{fontWeight: 900, fontSize: 88, lineHeight: 1.15, color: C.ink}}><Rich text={b.big} /></div>
		{b.small && <div style={{fontWeight: 700, fontSize: 44, color: C.soft, maxWidth: 860}}>{b.small}</div>}
	</Pop>
);

// Kiểu "list": danh sách có dấu — ok (✓ xanh), no (✗ xám, chữ gạch), plain
// {"type":"list","items":[{"at":7.3,"icon":"page","label":"Viết bài","state":"ok"}, …]}
const ListD: React.FC<{d: any}> = ({d}) => (
	<div style={{display: 'flex', flexDirection: 'column', gap: 26, width: 940}}>
		{d.items.map((it: any, i: number) => {
			const I = ICONS[it.icon] || IconPage;
			const no = it.state === 'no', ok = it.state === 'ok';
			return (
				<Pop key={i} at={it.at} style={{display: 'flex', alignItems: 'center', gap: 30, background: '#fff', border: `3px solid ${no ? C.pink : C.line}`, borderRadius: 28, padding: '24px 30px'}}>
					<div style={{width: 110, height: 110, borderRadius: 30, flex: 'none', background: no ? '#BDBCB6' : it.hot ? C.fill : '#111', display: 'grid', placeItems: 'center'}}><div style={{transform: 'scale(0.8)'}}><I /></div></div>
					<div style={{flex: 1, fontWeight: 800, fontSize: 46, whiteSpace: 'nowrap', color: no ? C.soft : C.ink, textDecoration: no ? 'line-through' : 'none', textDecorationColor: C.pink, textDecorationThickness: 6}}>{it.label}</div>
					{(ok || no) && (
						<div style={{width: 84, height: 84, borderRadius: 42, flex: 'none', display: 'grid', placeItems: 'center', background: ok ? '#22C55E' : C.pink}}>
							<svg width="48" height="48" viewBox="0 0 48 48" fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round">{ok ? <path d="M11 25 l9 9 l17-19" /> : <path d="M14 14 l20 20 M34 14 l-20 20" />}</svg>
						</div>
					)}
					{it.note && <div style={{fontWeight: 800, fontSize: 36, color: '#fff', background: C.pink, borderRadius: 10, padding: '4px 14px'}}>{it.note}</div>}
				</Pop>
			);
		})}
	</div>
);

const Diagram: React.FC<{id: string}> = ({id}) => {
	const d = DIAGRAMS[id];
	if (!d) return null;
	return d.type === 'hub' ? <Hub d={d} /> : d.type === 'pipeline' ? <Pipeline d={d} /> : d.type === 'compare' ? <Compare d={d} /> : d.type === 'swap' ? <Swap d={d} /> : d.type === 'list' ? <ListD d={d} /> : <Steps d={d} />;
};

// ---------------- phụ đề 1 dòng ----------------
const Caption: React.FC = () => {
	const f = useCurrentFrame();
	const t = f / FPS;
	const c = (CAPS as {s: number; e: number; words: string[]; keys: number[]}[]).find((x) => t >= x.s && t < x.e);
	if (!c) return null;
	return (
		<div style={{position: 'absolute', left: 43, right: 43, top: 1490, display: 'flex', justifyContent: 'center'}}>
			<div key={c.s} style={{fontWeight: 800, fontSize: 60, whiteSpace: 'nowrap', color: C.ink, display: 'flex', gap: 16}}>
				{(() => {
					const out: React.ReactNode[] = [];
					let i = 0;
					while (i < c.words.length) {
						if (c.keys.includes(i)) {
							const run: string[] = [];
							while (i < c.words.length && c.keys.includes(i)) run.push(c.words[i++]);
							out.push(<span key={`k${i}`} style={kwStyle()}>{run.join(' ')}</span>);
						} else {
							out.push(<span key={`w${i}`}>{c.words[i]}</span>);
							i++;
						}
					}
					return out;
				})()}
			</div>
		</div>
	);
};

export const Main: React.FC = () => (
	<AbsoluteFill style={{background: C.bg, fontFamily: FONT, color: C.ink}}>
		<Img src={staticFile('giay-nhau.png')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920}} />
		<Audio src={staticFile('voice.wav')} />
		{SFX.map((x, i) => (
			<Sequence key={i} from={F(x.at)} durationInFrames={F(x.dur ?? 2)}>
				<Audio src={staticFile(x.src)} volume={x.vol} />
			</Sequence>
		))}
		{TOPS.map((t, i) => (
			<Sequence key={i} from={F(t.s)} durationInFrames={F(t.e) - F(t.s)} layout="none">
				<Off.Provider value={F(t.s)}>
					<Top t={t} />
				</Off.Provider>
			</Sequence>
		))}
		<div style={{position: 'absolute', left: MID.l, top: MID.t, width: MID.w, height: MID.h}}>
			{BLOCKS.map((b, i) => {
				const prev = BLOCKS[i - 1];
				const anim = i > 0 && (prev.kind !== b.kind || b.kind === 'dg' || (b.kind === 'screen' && !!b.enter));
				return (
					<Sequence key={i} from={F(b.s)} durationInFrames={F(b.e) - F(b.s)} layout="none">
						<Off.Provider value={F(b.s)}>
							<Enter s={b.s} anim={anim}>
								{b.kind === 'speaker' ? <Speaker s={b.s} /> : b.kind === 'screen' ? <Screen b={b} /> : b.kind === 'cta' ? <Cta b={b} /> : <Diagram id={b.id} />}
							</Enter>
						</Off.Provider>
					</Sequence>
				);
			})}
		</div>
		<Caption />
	</AbsoluteFill>
);
