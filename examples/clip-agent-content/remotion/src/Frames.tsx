import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT} from './theme';

export type FrameItem = {id: string; type: 'brief' | 'pipeline' | 'folders' | 'result'; start: number; end: number; cues: number[]};

const PURPLE = '#8F1FB5';
const Bg: React.FC<{dur: number; children: React.ReactNode}> = ({dur, children}) => {
	const frame = useCurrentFrame();
	const op = interpolate(frame, [0, 6, dur - 6, dur], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	return (
		<AbsoluteFill style={{background: '#000', opacity: op, fontFamily: FONT}}>
			{children}
		</AbsoluteFill>
	);
};

const useAt = (cueRel: number) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	return spring({frame: frame - Math.round(cueRel * fps), fps, config: {damping: 14, stiffness: 180}});
};

const Title: React.FC<{lines: {t: string; hi?: boolean}[]; top?: number}> = ({lines, top = 210}) => {
	const p = useAt(0.05);
	return (
		<div style={{position: 'absolute', top, left: 60, right: 60, textAlign: 'center', opacity: Math.min(1, p * 2), transform: `translateY(${interpolate(p, [0, 1], [-40, 0])}px)`}}>
			<div style={{display: 'inline-flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', fontWeight: 900, fontSize: 70, color: '#fff', lineHeight: 1.2}}>
				{lines.map((w, i) => (
					<span key={i} style={w.hi ? {background: C.pink, color: '#fff', borderRadius: 16, padding: '0 18px'} : undefined}>{w.t}</span>
				))}
			</div>
		</div>
	);
};

const Tag: React.FC<{text: string; pink?: boolean}> = ({text, pink}) => (
	<div style={{background: pink ? C.pink : 'rgba(0,0,0,0.3)', color: '#fff', fontWeight: 900, fontSize: 34, borderRadius: 40, padding: '8px 30px', letterSpacing: 1.5, whiteSpace: 'nowrap', display: 'inline-block'}}>{text}</div>
);

const Row: React.FC<{cue: number; bg: string; children: React.ReactNode}> = ({cue, bg, children}) => {
	const p = useAt(cue);
	return (
		<div style={{background: bg, borderRadius: 34, padding: '18px 34px', display: 'flex', alignItems: 'center', gap: 26, opacity: Math.min(1, p * 2), transform: `translateX(${interpolate(p, [0, 1], [90, 0])}px)`, boxShadow: '0 12px 30px rgba(0,0,0,0.35)'}}>{children}</div>
	);
};

const MiniTag: React.FC<{text: string; w?: number}> = ({text, w = 200}) => (
	<div style={{background: 'rgba(0,0,0,0.3)', color: '#fff', fontWeight: 900, fontSize: 28, borderRadius: 30, padding: '6px 0', width: w, textAlign: 'center', letterSpacing: 1.5, flex: 'none'}}>{text}</div>
);

const Overlay: React.FC<{dur: number; children: React.ReactNode}> = ({dur, children}) => {
	const frame = useCurrentFrame();
	const op = interpolate(frame, [dur - 7, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	return <AbsoluteFill style={{opacity: op, fontFamily: FONT}}><div style={{position: 'absolute', top: 925, left: 60, right: 60, display: 'flex', flexDirection: 'column', gap: 20}}>{children}</div></AbsoluteFill>;
};

// Đồ hoạ chèn lên video (mặt người vẫn hiện phía trên)
const BriefFrame: React.FC<{item: FrameItem}> = ({item}) => {
	const dur = (item.end - item.start) * 30;
	const r = (i: number) => Math.max(0.1, item.cues[i] - item.start);
	const T: React.CSSProperties = {fontWeight: 800, fontSize: 42, color: '#fff', lineHeight: 1.2};
	return (
		<Overlay dur={dur}>
			<Row cue={r(0)} bg={PURPLE}><MiniTag text="PHẠM VI" /><div style={T}>Agent tự xác định</div></Row>
			<Row cue={r(1)} bg={PURPLE}><MiniTag text="NGUỒN" /><div style={T}>Thư viện quảng cáo · Fanpage · TikTok đối thủ</div></Row>
			<Row cue={r(2)} bg={C.pink}><MiniTag text="GIỚI HẠN" /><div style={T}>Thư viện Meta chỉ hiện quảng cáo đang chạy</div></Row>
		</Overlay>
	);
};

const PipelineFrame: React.FC<{item: FrameItem}> = ({item}) => {
	const dur = (item.end - item.start) * 30;
	const r = (i: number) => Math.max(0.1, item.cues[i] - item.start);
	const steps = ['Chốt brief', 'Quét quảng cáo đối thủ', 'Ghi vào kho research', 'Đẩy lên Sheet'];
	return (
		<Overlay dur={dur}>
			{steps.map((t, i) => (
				<Row key={i} cue={r(i)} bg={i === 3 ? C.pink : PURPLE}>
					<div style={{width: 64, height: 64, borderRadius: 32, background: i === 3 ? '#fff' : C.pink, color: i === 3 ? C.pink : '#fff', fontWeight: 900, fontSize: 38, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}>{i + 1}</div>
					<div style={{fontWeight: 800, fontSize: 46, color: '#fff'}}>{t}</div>
				</Row>
			))}
		</Overlay>
	);
};

const FolderIcon: React.FC<{color: string}> = ({color}) => (
	<div style={{position: 'relative', width: 70, height: 54, flex: 'none'}}>
		<div style={{position: 'absolute', left: 0, top: 0, width: 30, height: 14, background: color, borderRadius: '8px 8px 0 0'}} />
		<div style={{position: 'absolute', left: 0, top: 10, width: 70, height: 44, background: color, borderRadius: 10}} />
	</div>
);

const NAMES = ['Business & Brand Context', 'Content System', 'Media Assets', 'RBL Content Agent Team', 'Reports'];

const FoldersFrame: React.FC<{item: FrameItem}> = ({item}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const dur = (item.end - item.start) * 30;
	const r = (i: number) => Math.max(0.1, item.cues[i] - item.start);
	const pBox = useAt(r(0));
	const pAgent = useAt(r(2));
	const t = frame / fps;
	const push = r(3);
	return (
		<Bg dur={dur}>
			<Title lines={[{t: 'KẾT QUẢ'}, {t: 'TỰ VỀ ĐÚNG THƯ MỤC', hi: true}]} />
			<div style={{position: 'absolute', top: 430, left: 70, width: 940, height: 790, border: `6px solid #8F1FB5`, borderRadius: 50, opacity: Math.min(1, pBox * 2), transform: `scale(${interpolate(pBox, [0, 1], [0.92, 1])})`}}>
				<div style={{position: 'absolute', top: -34, left: 40}}><Tag text="FOLDER TỔNG" pink /></div>
				{NAMES.map((n, i) => {
					const cue = r(1) + i * 0.22;
					const p = useAt(cue);
					const hit = t > push + i * 0.28 && t < push + i * 0.28 + 0.9;
					return (
						<div key={n} style={{position: 'absolute', top: 70 + i * 140, left: 44, right: 44, height: 112, borderRadius: 30, display: 'flex', alignItems: 'center', gap: 28, padding: '0 36px', background: hit ? C.pink : '#8F1FB5', opacity: Math.min(1, p * 2), transform: `translateX(${interpolate(p, [0, 1], [60, 0])}px)`}}>
							<FolderIcon color="#fff" />
							<div style={{fontWeight: 800, fontSize: 46, color: '#fff'}}>{n}</div>
						</div>
					);
				})}
			</div>
			<div style={{position: 'absolute', top: 1255, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 26, opacity: Math.min(1, pAgent * 2), transform: `translateY(${interpolate(pAgent, [0, 1], [50, 0])}px)`}}>
				<div style={{background: C.pink, color: '#fff', fontWeight: 900, fontSize: 52, borderRadius: 50, padding: '14px 54px'}}>AGENT</div>
				<div style={{fontWeight: 900, fontSize: 64, color: '#fff', transform: `translateY(${t > push ? -Math.abs(Math.sin(t * 7)) * 14 : 0}px)`}}>↑</div>
				<div style={{background: '#8F1FB5', color: '#fff', fontWeight: 900, fontSize: 34, borderRadius: 40, padding: '8px 30px', letterSpacing: 1.5}}>TỰ ĐẨY VÀO</div>
			</div>
		</Bg>
	);
};

const ResultFrame: React.FC<{item: FrameItem}> = ({item}) => (
	<Bg dur={(item.end - item.start) * 30}><Title top={250} lines={[{t: 'KẾT QUẢ'}, {t: 'RESEARCH TỰ VỀ SHEET', hi: true}]} /></Bg>
);

export const FrameView: React.FC<{item: FrameItem}> = ({item}) =>
	item.type === 'result' ? <ResultFrame item={item} /> : item.type === 'brief' ? <BriefFrame item={item} /> : item.type === 'pipeline' ? <PipelineFrame item={item} /> : <FoldersFrame item={item} />;
