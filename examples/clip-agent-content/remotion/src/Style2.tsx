import {AbsoluteFill, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ScreenCard} from './Card';
import {FrameView} from './Frames';
import {Chip, TitleCard} from './Overlays';

const FPS = 30;
const PINK = '#FF2D9B';
const FONT = '"Be Vietnam Pro", sans-serif';

// Keyword chính (ưu tiên từ trên xuống): mỗi dòng phụ đề chỉ bôi hồng MỘT cụm quan trọng nhất
const PRIORITY: string[][] = [['brief'], ['research'], ['sheet'], ['google', 'drive'], ['drive'], ['folder', 'tổng'], ['folder', 'con'], ['kết', 'quả'], ['giới', 'hạn'], ['quảng', 'cáo', 'đối', 'thủ'], ['claude', 'code'], ['claude'], ['quét'], ['lệnh'], ['mô', 'tả'], ['nguồn'], ['kiến', 'thức']];
const norm = (w: string) => w.toLowerCase().replace(/[.,?!]/g, '');
const pickKey = (words: any[]): Set<number> => {
	const ws = words.map((w) => norm(w.w));
	for (const pat of PRIORITY) {
		for (let i = 0; i + pat.length <= ws.length; i++) {
			if (pat.every((x, k) => ws[i + k] === x)) return new Set(pat.map((_, k) => i + k));
		}
	}
	return new Set();
};

const Grid: React.FC = () => (
	<AbsoluteFill style={{background: '#08080c'}}>
		<div style={{position: 'absolute', inset: 0, backgroundImage: 'linear-gradient(rgba(255,255,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.07) 1px, transparent 1px)', backgroundSize: '56px 56px'}} />
		<div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.75) 100%)'}} />
	</AbsoluteFill>
);

const Magenta: React.FC = () => (
	<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 22%, #e0208f 0%, #8d1168 34%, #2a0630 68%, #0d0212 100%)'}} />
);

const Avatar: React.FC<{d?: number; y?: number}> = ({d = 420, y = 1400}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const p = spring({frame, fps, config: {damping: 14, stiffness: 190}});
	const S = d / 760; // vùng mặt 760×760 trong video 1080×1920
	return (
		<div style={{position: 'absolute', left: 540 - d / 2, top: y - d / 2, width: d, height: d, borderRadius: d / 2, overflow: 'hidden', boxShadow: '0 18px 50px rgba(0,0,0,0.55)', border: '5px solid rgba(255,255,255,0.9)', boxSizing: 'content-box', marginLeft: -5, marginTop: -5, transform: `scale(${interpolate(p, [0, 1], [0.7, 1])})`, opacity: Math.min(1, p * 2)}}>
			<OffthreadVideo src={staticFile('base.mp4')} muted style={{position: 'absolute', width: 1080 * S, height: 1920 * S, left: -270 * S, top: -300 * S, maxWidth: 'none', filter: 'brightness(1.14) contrast(1.03)'}} />
		</div>
	);
};

const Flash: React.FC = () => {
	const frame = useCurrentFrame();
	return <AbsoluteFill style={{background: '#fff', opacity: interpolate(frame, [0, 5], [0.55, 0], {extrapolateRight: 'clamp'}), pointerEvents: 'none'}} />;
};

// Tiêu đề cho từng cảnh màn hình: dòng lớn + dòng phụ, nằm phía trên màn hình
const SectionTitle: React.FC<{big: string; sub: string}> = ({big, sub}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const p = spring({frame, fps, config: {damping: 12, stiffness: 200}});
	const gl = frame < 9 ? (9 - frame) * 2.2 : 0;
	const sh = `${gl}px 0 0 rgba(0,255,255,0.8), ${-gl}px 0 0 rgba(255,45,155,0.9)`;
	return (
		<div style={{position: 'absolute', top: 215, left: 40, right: 40, textAlign: 'center', opacity: Math.min(1, p * 2.5), transform: `scale(${interpolate(p, [0, 1], [1.2, 1])})`, fontFamily: FONT, fontStyle: 'italic', fontWeight: 900, color: '#fff', textShadow: sh}}>
			<div style={{fontSize: 112, lineHeight: 1.0, letterSpacing: 2}}>{big}</div>
			<div style={{fontSize: 58, marginTop: 14, fontWeight: 800, color: '#fff'}}>{sub}</div>
		</div>
	);
};

const PixelStar: React.FC<{x: number; y: number; s?: number; delay?: number; rot?: number}> = ({x, y, s = 14, delay = 0, rot = 0}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const p = spring({frame: frame - delay * fps, fps, config: {damping: 9, stiffness: 220}});
	const cells = [[0, 1, 0], [1, 1, 1], [0, 1, 0]];
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `scale(${p}) rotate(${rot + Math.sin(frame / 8) * 6}deg)`, filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.4))'}}>
			{cells.map((row, i) => (
				<div key={i} style={{display: 'flex'}}>
					{row.map((c, k) => <div key={k} style={{width: s * 2, height: s * 2, background: c ? (i === 1 && k === 1 ? '#fff' : PINK) : 'transparent'}} />)}
				</div>
			))}
		</div>
	);
};

const StyledCaptions: React.FC<{pages: any[]; layouts: any[]; hide: any[]; floats: any[]}> = ({pages, layouts, hide, floats}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	const page = pages.find((p) => t >= p.start && t < p.end);
	if (!page) return null;
	if (hide.some((h) => t >= h.start && t < h.end)) return null;
	const lay = layouts.find((l) => t >= l.start && t < l.end);
	const floatOn = floats.some((f) => t >= f.start && t < f.end);
	const y = lay ? (lay.capY ?? (lay.type === 'face' ? (floatOn ? 1555 : 1290) : lay.type === 'overlay' ? 1555 : 1405)) : 1290;
	const flat = page.lines.flat();
	const keys = pickKey(flat);
	const pf = frame - Math.round(page.start * fps);
	const sc = interpolate(spring({frame: pf, fps, config: {damping: 14, stiffness: 230}}), [0, 1], [0.88, 1]);
	return (
		<div style={{position: 'absolute', left: 40, right: 40, top: y, transform: `translateY(-50%) scale(${sc})`, opacity: interpolate(pf, [0, 3], [0, 1], {extrapolateRight: 'clamp'}), textAlign: 'center', fontFamily: FONT, fontStyle: 'italic', fontWeight: 800, fontSize: 66, lineHeight: 1.15, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 18}}>
			{flat.map((w: any, wi: number) => {
				const key = keys.has(wi);
				return (
					<span key={w.i} style={{color: key ? PINK : '#fff', fontWeight: key ? 900 : 800, WebkitTextStroke: key ? '10px #fff' : '9px #1b0620', paintOrder: 'stroke fill', textShadow: '0 6px 16px rgba(0,0,0,0.45)'}}>{w.w}</span>
				);
			})}
		</div>
	);
};

export const Style2: React.FC<any> = (p) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	const lay = p.layouts.find((l: any) => t >= l.start && t < l.end);
	const faceFull = !lay || lay.type === 'face';
	const zoomK = lay && faceFull ? 1 + 0.06 * Math.min(1, (t - lay.start) / Math.max(1, lay.end - lay.start)) : 1;
	const ease = (x: number) => Math.min(1, Math.max(0, x));
	let f = 0;
	for (const s of p.shifts ?? []) f = Math.max(f, ease((t - s.start) / 0.35) * ease((s.end - t) / 0.3));
	let punch = 0;
	for (const pt of p.punches ?? []) if (t >= pt && t < pt + 0.4) punch = Math.max(punch, 0.05 * (1 - (t - pt) / 0.4));
	const card = (id: string) => [...p.screens, ...(p.topScreens ?? [])].find((s: any) => s.id === id);
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<Sequence from={0} durationInFrames={Math.round(p.baseDur * FPS)}>
				<AbsoluteFill style={{transform: `translateY(${-130 * f}px) scale(${(zoomK + 0.1 * f) * (1 + punch)})`, transformOrigin: 'top center'}}>
					<OffthreadVideo src={staticFile('base.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(1.14) contrast(1.03) saturate(1.05)'}} />
				</AbsoluteFill>
			</Sequence>
			{p.layouts.map((l: any, i: number) => {
				const dur = Math.round((l.end - l.start) * FPS);
				return (
					<Sequence key={i} from={Math.round(l.start * FPS)} durationInFrames={dur}>
						{l.type === 'grid' && <Grid />}
						{l.type === 'magenta' && <Magenta />}
						{l.card && card(l.card) && <TopCard item={card(l.card)} l={l} />}
						{l.title && <SectionTitle big={l.title[0]} sub={l.title[1]} />}
						{l.chip && <Chip text={l.chip} dur={Math.round(3 * FPS)} />}
						{l.flash && <Flash />}
					</Sequence>
				);
			})}
			{p.floats.map((f: any) => (
				<Sequence key={f.id} from={Math.round(f.start * FPS)} durationInFrames={Math.round((f.end - f.start) * FPS)}>
					<ScreenCard item={f} />
				</Sequence>
			))}
			{p.frames.map((fr: any) => (
				<Sequence key={fr.id} from={Math.round(fr.start * FPS)} durationInFrames={Math.round((fr.end - fr.start) * FPS)}>
					<FrameView item={fr} />
				</Sequence>
			))}
			{p.stickers.map((s: any, i: number) => (
				<Sequence key={'s' + i} from={Math.round(s.start * FPS)} durationInFrames={Math.round((s.end - s.start) * FPS)}>
					<PixelStar x={s.x} y={s.y} s={s.s} rot={s.rot} />
				</Sequence>
			))}
			{p.texts.map((c: any, i: number) => (
				<Sequence key={'t' + i} from={Math.round(c.start * FPS)} durationInFrames={Math.round((c.end - c.start) * FPS)}>
					<TitleCard lines={c.lines} size={c.size} pop={c.pop} top={c.top} dur={Math.round((c.end - c.start) * FPS)} />
				</Sequence>
			))}
			{(p.icons ?? []).map((ic: any, i: number) => (
				<Sequence key={'i' + i} from={Math.round(ic.start * FPS)} durationInFrames={Math.round((ic.end - ic.start) * FPS)}>
					<BrandIcon name={ic.name} x={ic.x} y={ic.y} size={ic.size ?? 110} delay={ic.delay ?? 0} />
				</Sequence>
			))}
			{(p.emojis ?? []).map((e: any, i: number) => (
				<Sequence key={'e' + i} from={Math.round(e.start * FPS)} durationInFrames={Math.round((e.end - e.start) * FPS)}>
					<Emoji x={e.x} y={e.y} e={e.e} />
				</Sequence>
			))}
			<div style={{position: 'absolute', top: 0, left: 0, height: 8, width: (t / (p.baseDur || 1)) * 1080, background: PINK, boxShadow: '0 0 14px rgba(255,45,155,0.8)'}} />
			<StyledCaptions pages={p.pages} layouts={p.layouts} hide={p.hideCaptions ?? []} floats={p.floats ?? []} />
		</AbsoluteFill>
	);
};

const TopCard: React.FC<{item: any; l: any}> = ({item, l}) => {
	// thẻ màn hình bắt đầu từ mốc của chính nó nhưng nằm trong bố cục này
	const offset = Math.max(0, l.start - item.start);
	return (
		<Sequence from={0}>
			<TopCardInner item={item} offset={offset} l={l} />
		</Sequence>
	);
};

const TopCardInner: React.FC<{item: any; offset: number; l: any}> = ({item, offset, l}) => {
	// Dùng ScreenCard với thời gian lệch: cắt từ giây (l.start - item.start) của dải màn hình
	const it = l.type === 'overlay'
		? {...item, start: l.start, end: l.end, W: 888, H: 500, top: 895, R: 36, bw: 7, left: 96, _off: offset}
		: {...item, start: l.start, end: l.end, W: 1040, H: 760, top: l.cardTop ?? 500, R: 26, bw: 6, left: 20, _off: offset};
	return <ScreenCard item={it} />;
};

const ICON_COLOR: Record<string, string> = {claude: '#D97757', facebook: '#0866FF', meta: '#0081FB', tiktok: '#111111', googledrive: '#1FA463', googlesheets: '#188038', instagram: '#E4405F', youtube: '#FF0000'};

// Icon thương hiệu trong huy hiệu tròn trắng: nảy vào, nhún nhẹ, lắc nhẹ
const BrandIcon: React.FC<{name: string; x: number; y: number; size: number; delay?: number}> = ({name, x, y, size, delay = 0}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const pp = spring({frame: frame - delay * fps, fps, config: {damping: 8, stiffness: 200}});
	const bob = Math.sin((frame + delay * 30) / 9) * 6;
	return (
		<div style={{position: 'absolute', left: x, top: y + bob, width: size, height: size, borderRadius: size / 2, background: '#fff', boxShadow: '0 10px 28px rgba(0,0,0,0.45)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pp}) rotate(${Math.sin((frame + delay * 30) / 11) * 7}deg)`}}>
			<div style={{width: size * 0.56, height: size * 0.56, backgroundColor: ICON_COLOR[name] ?? '#222', WebkitMaskImage: `url(${staticFile('icons/' + name + '.svg')})`, maskImage: `url(${staticFile('icons/' + name + '.svg')})`, WebkitMaskSize: 'contain', maskSize: 'contain', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center', maskPosition: 'center'}} />
		</div>
	);
};

const Emoji: React.FC<{x: number; y: number; e: string}> = ({x, y, e}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const pp = spring({frame, fps, config: {damping: 8, stiffness: 220}});
	return <div style={{position: 'absolute', left: x, top: y, fontSize: 120, transform: `scale(${pp}) rotate(${Math.sin(frame / 7) * 8}deg)`, filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.45))'}}>{e}</div>;
};
